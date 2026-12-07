/* Run the actual Cooja script loop with host mocks, not a second collector.
 * This checks wiring only: Java/Nashorn, radio delivery and camera inference
 * still require the real Cooja smoke test in the Linux VM.
 */
var assert=require('assert'),fs=require('fs'),path=require('path'),vm=require('vm');
var source=['camera_latency.js','camera_view.js','camera_dashboard_model.js','camera_local.js'].map(function(name){
  // Cooja's ScriptParser rewrites TIMEOUT before evaluating the script. The
  // callback contains statements and is not ordinary JavaScript argument syntax.
  return fs.readFileSync(path.join(__dirname,'../tools',name),'utf8').replace(/^TIMEOUT[^\n]*\n/m,'');
}).join('\n');

function run(events,options) {
  options=options||{};
  var files={},output='',writes=[],scheduled=[],speeds=[],boards=[],images=[];
  var wall=1000,mono=100,index=0,stopped={},passed=false;
  var ctx,serialFailures=options.serialFailures||0;
  function JString(value) {this.value=Buffer.isBuffer(value)?value.toString('utf8'):String(value);}
  JString.prototype.toString=function(){return this.value;};
  JString.prototype.getBytes=function(encoding){assert.strictEqual(encoding,'UTF-8');return Buffer.from(this.value,'utf8');};
  function File(parent,name) {this.path=name===undefined?String(parent):String(parent)+'/'+name;}
  File.prototype.toString=function(){return this.path;};
  File.prototype.toPath=function(){return this.path;};
  File.prototype.mkdirs=function(){return true;};
  File.prototype.getName=function(){return this.path.split('/').pop();};
  File.prototype.getAbsolutePath=function(){return this.path;};
  File.prototype.isFile=function(){return Object.prototype.hasOwnProperty.call(files,this.path);};
  File.prototype.length=function(){return Buffer.byteLength(files[this.path]||'','utf8');};
  var Files={
    write:function(p,bytes,opts){
      assert(Buffer.isBuffer(bytes));
      files[p]=(opts && opts.indexOf('APPEND')>=0 ? files[p]||'' : '')+bytes.toString('utf8');
    },
    readAllBytes:function(p){if(!(p in files))throw Error('No such file');return Buffer.from(files[p],'utf8');},
    move:function(from,to,opts){
      assert(opts.indexOf('REPLACE_EXISTING')>=0 && opts.indexOf('ATOMIC_MOVE')>=0);
      files[to]=files[from];delete files[from];
    }
  };
  var serial={writeString:function(s){
    if(serialFailures>0){serialFailures--;throw Error('temporary serial write failure');}
    writes.push(String(s));
  }};
  var motes={};
  for(var id=1;id<=7;id++) (function(id){
    motes[id]={getInterfaces:function(){return {
      getLog:function(){return serial;}
    };}};
  })(id);
  var types={
    'java.util.concurrent.ConcurrentLinkedQueue':function(){this.values=[];this.offer=function(v){this.values.push(v);};this.peek=function(){return this.values.length?this.values[0]:null;};this.poll=function(){return this.values.length?this.values.shift():null;};},
    'java.util.concurrent.atomic.AtomicReference':function(){this.value=null;this.get=function(){return this.value;};this.set=function(v){this.value=v;};},
    'java.io.File':File,'java.nio.file.Files':Files,
    'java.nio.file.StandardCopyOption':{REPLACE_EXISTING:'REPLACE_EXISTING',ATOMIC_MOVE:'ATOMIC_MOVE'},
    'java.nio.file.StandardOpenOption':{CREATE:'CREATE',APPEND:'APPEND'},
    'java.lang.String':JString,
    'java.lang.System':{
      currentTimeMillis:function(){return wall;},nanoTime:function(){return mono*1000000;},
      getProperty:function(name,fallback){
        if(name==='btl.camera.dir')return '/runtime';
        if(name==='btl.camera.test_results')return options.testResults===undefined?null:String(options.testResults);
        return fallback===undefined?null:fallback;
      }
    }
  };
  ctx={
    // Native Swing rendering is tested separately in Java 8/Nashorn.
    CameraDashboard:function(sim,warn,send,publishLayout){
      assert.strictEqual(typeof send,'function','unified report window must forward camera controls');
      this.update=function(s){boards.push(JSON.parse(JSON.stringify(s)));};
      this.updatePreview=function(bytes,session,frame){images.push({session:session,frame:frame,size:bytes.length});};
      this.close=function(){};this.send=send;
    },
    Java:{type:function(name){assert(name in types,'Unexpected Java type '+name);return types[name];},
      to:function(values,type){assert(/\[\]$/.test(type));return Array.from(values);}},
    java:{lang:{String:JString,Double:{valueOf:function(n){return n;}}}},
    log:{log:function(s){output+=s;},testFailed:function(){throw Error('Cooja testFailed');},testOK:function(){passed=true;}},
    sim:{getMoteWithID:function(id){return motes[id]||null;},setSpeedLimit:function(value){speeds.push(value);}},
    GENERATE_MSG:function(delay,msg){scheduled.push([delay,msg]);},
    YIELD:function(){
      if(index>=events.length)throw stopped;
      var event=events[index++];wall=event.wall;mono=event.mono;
      ctx.time=event.sim*1000;ctx.id=event.id||2;ctx.mote=motes[ctx.id];ctx.msg=event.msg;
      if(event.frame!==undefined) {
        var frame={session:ctx.status.session,frame:0,timestamp_ms:wall-5,recognized_ms:wall-25,
          timing_source:'recognition',present:1,right:1,left:0,target:3,step:20};
        Object.keys(event.frame).forEach(function(key){frame[key]=event.frame[key];});
        files['/runtime/frame.json']=JSON.stringify(frame);
      }
      if(event.raw!==undefined)files['/runtime/frame.json']=event.raw;
      if(event.view!==undefined) {
        var view={session:ctx.status.session,camera_session:'camera-one',timestamp_ms:wall,
          frame:1,alive:true,enabled:false,has_image:true,count_a:3,count_b:0,total:3,
          mode:'PREVIEW',target:0,step:20,control_revision:-1};
        Object.keys(event.view).forEach(function(key){view[key]=event.view[key];});
        files['/runtime/camera_view.json']=JSON.stringify(view);
        files['/runtime/camera_view.jpg']=Buffer.from([255,216,255,217]);
      }
      if(event.action)ctx.dashboard.send(event.action,event.cameraSession);
    }
  };
  vm.createContext(ctx);
  try {vm.runInContext(source,ctx,{timeout:5000});assert.fail('loop should yield until fixture exhaustion');}
  catch(e){if(e!==stopped)throw e;}
  var state=JSON.parse(files['/runtime/status.json']);
  return {state:state,files:files,output:output,writes:writes,scheduled:scheduled,speeds:speeds,
    boards:boards,images:images,passed:passed,context:ctx};
}
function event(msg,sim,id) {return {msg:msg,sim:sim,wall:1000+sim,mono:100+sim,id:id||2};}
function poll(sim,frame,raw) {
  var e=event('LOCAL_CAMERA_POLL',sim);if(frame!==undefined)e.frame=frame;if(raw!==undefined)e.raw=raw;return e;
}
function csvRows(result) {
  var csv=result.files['/runtime/'+result.state.latency_file].trim().split('\n');
  var header=csv.shift().split(',');
  return csv.map(function(line){var row={},values=line.split(',');assert.strictEqual(values.length,header.length);
    header.forEach(function(key,i){row[key]=values[i];});return row;});
}

var fixture=[event('BTL,STATE,3,0,50,0',0,3),event('CAM,READY',0),poll(50,{frame:10,ai_ms:123}),
  event('CAM,INPUT,10,1,1,0,3,20',51)];
// None of these fresh-looking but invalid observations may reach the serial port.
fixture.push(poll(100,{frame:11,session:'wrong-session'}));
fixture.push(poll(110,{frame:11,timestamp_ms:0}));
fixture.push(poll(120,{frame:11,recognized_ms:'1095'}));
fixture.push(poll(130,{frame:11,recognized_ms:null}));
fixture.push(poll(140,{frame:11,recognized_ms:639}));
fixture.push(poll(150,{frame:11,recognized_ms:1351}));
fixture.push(poll(160,{frame:11,timestamp_ms:1361}));
fixture.push(poll(170,{frame:11,recognized_ms:1145.5}));
fixture.push(poll(180,{frame:11,present:0,right:1}));
fixture.push(poll(190,{frame:11,right:32}));
fixture.push(poll(200,{frame:11,target:8}));
fixture.push(poll(210,{frame:11,step:0}));
fixture.push(poll(220,{frame:10,right:2})); // valid but repeated frame
fixture.push(poll(230,undefined,'{"session":'));
fixture.push(poll(240,undefined,new Array(2050).join('x')));
fixture.push(poll(350,{frame:16})); // Keep candidate input continuous across the hold.
fixture.push(poll(650,{frame:22}));
fixture.push(event('DEBUG: CAM,DETECT,22,1,1,0,3,20,1,10\r\n',650));
fixture.push(event('BTL,SEND,1,3,1,2,0',655));
fixture.push(event('BTL,APPLY,3,1,1,2,0,0,50,0,1,50,0,2,0',675,3));
fixture.push(event('BTL,APPLY,3,1,1,2,0,1,50,0,1,50,0,2,1',680,3));
fixture.push(event('BTL,ACK,1,3,1,1,50,0,0',690));
fixture.push(event('CAM,RESULT,22,1,1,1',700));
fixture.push(event('CAM,RESULT,22,1,1,1',701)); // Duplicate result must not append CSV again.
var result=run(fixture);
assert.deepStrictEqual(result.writes,['F,10,1,1,0,3,20','F,16,1,1,0,3,20','F,22,1,1,0,3,20']);
assert.deepStrictEqual(result.speeds,[1]);
assert.strictEqual(result.scheduled.length,1+fixture.filter(function(e){return e.msg==='LOCAL_CAMERA_POLL';}).length);
result.scheduled.forEach(function(s){assert.deepStrictEqual(s,[50,'LOCAL_CAMERA_POLL']);});
assert.strictEqual(result.state.state,'ready');
assert.strictEqual(result.state.last_frame,22);
assert.deepStrictEqual(result.state.result,{frame:22,number:1,confirmed:1,expected:1});
var timing=result.state.latency,node=timing.nodes['3'];
assert.strictEqual(timing.session,result.state.session);
assert.strictEqual(timing.start_frame,10);assert.strictEqual(timing.frame,22);
assert.strictEqual(timing.received,1);assert.strictEqual(timing.confirmed,1);assert.strictEqual(timing.complete,true);
assert.strictEqual(node.camera_to_node_ms,650);assert.strictEqual(node.trigger_to_node_ms,50);
assert.strictEqual(node.input_to_node_sim_ms,625);assert.strictEqual(node.network_ms,20);assert.strictEqual(node.rtt_ms,35);
assert.deepStrictEqual(result.state.lamps['3'],{on:1,brightness:50,mode:0});
assert.strictEqual(result.state.camera.total,1);
assert.strictEqual(result.state.edge_input.total,1);
assert.deepStrictEqual(result.state.stats,{commands:1,acks:1,failed:0,completed_gestures:1,completed_commands:1,completed_acks:1});
assert(result.boards.some(function(s){return s.camera && s.camera.ai_ms===123;}));
assert.strictEqual(result.boards[result.boards.length-1].latency.nodes['3'].camera_to_node_ms,650);
assert.strictEqual(result.state.window_layout,undefined,'report view must not ask camera to create another window');
assert.strictEqual(result.state.report_dir,'/runtime','PNG reports should be saved inside local runtime');
var rows=csvRows(result);assert.strictEqual(rows.length,1);
assert.strictEqual(rows[0].camera_to_node_ms,'650.000');assert.strictEqual(rows[0].network_ms,'20.000');
assert.strictEqual(rows[0].outcome,'received_confirmed');
assert(result.output.indexOf('LATENCY_CSV,/runtime/latency-')>=0);
assert.strictEqual((result.output.match(/^LATENCY,/gm)||[]).length,1);
assert.strictEqual(result.output.indexOf('CAMERA_ANNOTATION_WARNING'),-1,
  'dashboard must not depend on Visualizer attributes');
var initial=run([event('BTL,STATE,3,0,70,0',0,3),event('CAM,READY',0)]);
assert.deepStrictEqual(initial.state.lamps['3'],{on:0,brightness:70,mode:0});

// A delayed result for the previous gesture cannot mark a new command ready
// or restore the previous result while the new command is still in flight.
var next=fixture.concat([poll(850,{frame:30,right:3,target:5}),
  poll(1150,{frame:36,right:3,target:5}),poll(1450,{frame:42,right:3,target:5}),
  event('CAM,DETECT,42,2,3,0,5,20,2,30',1450),event('CAM,RESULT,22,1,1,1',1451)]);
var inFlight=run(next);
assert.strictEqual(inFlight.state.state,'busy','late result must not finish the active gesture');
assert.strictEqual(inFlight.state.result,null,'late result must not restore a previous result');
assert.strictEqual(inFlight.state.latency.frame,42);assert.strictEqual(inFlight.state.latency.trial,2);
assert.strictEqual(inFlight.state.latency.complete,false);assert.strictEqual(csvRows(inFlight).length,1);
next=next.concat([event('BTL,SEND,2,5,2,1,0',1455),
  event('BTL,APPLY,5,2,2,1,0,1,50,0,0,50,0,3,0',1475,5),
  event('BTL,ACK,2,5,2,0,50,0,0',1490),event('CAM,RESULT,42,2,1,1',1500),
  event('CAM,RESULT,22,1,1,1',1501)]);
var second=run(next);
assert.strictEqual(second.state.result.frame,42);assert.strictEqual(second.state.latency.frame,42);
rows=csvRows(second);assert.strictEqual(rows.length,2);assert.strictEqual(rows[1].frame,'42');
assert.strictEqual(rows[1].node,'5');assert.strictEqual(rows[1].network_ms,'20.000');

// Legacy publishers retain publish-time data; a missing ACK does not erase
// the observed arrival. Nodes with no arrival retain empty CSV timing.
var group=[event('CAM,READY',0),poll(50,{frame:1,recognized_ms:undefined,timing_source:undefined}),
  poll(350,{frame:2,recognized_ms:undefined,timing_source:undefined}),
  poll(650,{frame:3,recognized_ms:undefined,timing_source:undefined}),
  event('CAM,DETECT,3,6,7,7,3,20,1,1',650)];
for(var id=3;id<=7;id++) {
  var offset=(id-3)*300,seq=id-2;
  group.push(event('BTL,SEND,'+seq+','+id+',1,6,0',655+offset));
  if(id!==7)group.push(event('BTL,APPLY,'+id+','+seq+',1,6,0,0,50,0,1,50,0,2,0',675+offset,id));
  group.push(event((id===3 || id===7 ? 'BTL,FAIL,'+seq+','+id+',1' :
    'BTL,ACK,'+seq+','+id+',1,1,50,0,0'),690+offset));
}
group.push(event('CAM,RESULT,3,6,3,5',2000));
var partial=run(group,{testResults:1});
assert(partial.passed);assert.strictEqual(partial.state.test_results,1);
assert.strictEqual(partial.state.latency.received,4);assert.strictEqual(partial.state.latency.confirmed,3);
assert.strictEqual(partial.state.latency.timing_source,'publish');
assert.deepStrictEqual(partial.state.lamps['3'],{on:1,brightness:50,mode:0},'received state survives a lost ACK');
assert.deepStrictEqual(partial.state.stats,{commands:5,acks:3,failed:2,completed_gestures:1,completed_commands:5,completed_acks:3});
assert.strictEqual(partial.context.cameraDashboardModel(partial.state).rate,'ACK rate (completed): 60.0%');
rows=csvRows(partial);assert.strictEqual(rows.length,5);
assert.strictEqual(rows[0].outcome,'received_no_ack');assert.strictEqual(rows[0].rtt_ms,'');
assert.strictEqual(rows[4].outcome,'not_received');assert.strictEqual(rows[4].camera_to_node_ms,'');
assert.strictEqual(rows[0].timing_source,'publish');

// Broken serial input is contained; the next valid sample still enters Edge.
var recovered=run([event('CAM,READY',0),poll(50,{frame:1}),poll(100,{frame:2}),
  poll(700,{frame:3,timestamp_ms:0})],{serialFailures:1});
assert.deepStrictEqual(recovered.writes,['F,2,1,1,0,3,20']);
assert.strictEqual(recovered.state.last_frame,2);assert.strictEqual(recovered.state.input_fresh,false);
assert.strictEqual(recovered.context.latency.frames[1],undefined,'failed serial write is not an ingested frame');
assert.strictEqual(recovered.scheduled.length,4);
// A paused camera is still visible in the report window, but its JPEG never
// becomes a gesture sample or changes the recognition timing path.
var preview1=poll(50);preview1.view={frame:1};
var enable=poll(100);enable.action='e';enable.cameraSession='camera-one';
var all=poll(150);all.action='a';all.cameraSession='camera-one';
var preview2=poll(250);preview2.view={frame:2,enabled:true,control_revision:1};
var combined=run([event('CAM,READY',0),preview1,enable,all,preview2]);
assert.strictEqual(combined.writes.length,0,'camera preview must not feed the gate');
assert.strictEqual(combined.state.camera_view.enabled,true);
assert.strictEqual(combined.state.camera_view_fresh,true);
assert.deepStrictEqual(combined.images,[{session:'camera-one',frame:1,size:4},{session:'camera-one',frame:2,size:4}]);
var command=JSON.parse(combined.files['/runtime/camera_control.json']);
assert.strictEqual(command.action,'a');assert.strictEqual(command.revision,2);
assert.strictEqual(command.camera_session,'camera-one');assert.strictEqual(command.session,combined.state.session);
assert.strictEqual(combined.state.stats.commands,0);
assert.strictEqual(combined.context.cameraDashboardModel(combined.state).camera,'Camera: 3 + 0 = 3');
// Until the camera acknowledges Enable, another click cannot overwrite it.
var waiting=run([event('CAM,READY',0),preview1,enable,all]);
command=JSON.parse(waiting.files['/runtime/camera_control.json']);
assert.strictEqual(command.action,'e');assert.strictEqual(command.revision,1);
// A webcam may open during RPL warmup: show image, hold sensor input until READY.
var warmPoll=poll(50,{frame:1});warmPoll.view={frame:1};
var warming=run([warmPoll]);
assert.strictEqual(warming.state.state,'warming');
assert.strictEqual(warming.state.camera_view_fresh,true);
assert.strictEqual(warming.writes.length,0);
assert.strictEqual(warming.images.length,1);
// Pending actions for an older displayed camera cannot reach a replacement.
var replaced=poll(150);replaced.view={frame:1,camera_session:'camera-two'};
replaced.action='e';replaced.cameraSession='camera-one';
var restarted=run([event('CAM,READY',0),preview1,replaced]);
assert.strictEqual(restarted.state.camera_view.camera_session,'camera-two');
assert.strictEqual(restarted.files['/runtime/camera_control.json'],undefined);
// Stale previews cannot receive a queued action, even if UI callbacks lag.
var staleAction=poll(2501);staleAction.action='e';staleAction.cameraSession='camera-one';
var stale=run([event('CAM,READY',0),preview1,staleAction]);
assert.strictEqual(stale.state.camera_view_fresh,false);
assert.strictEqual(stale.files['/runtime/camera_control.json'],undefined);
var foreign=poll(50);foreign.view={session:'previous-simulation'};
var isolated=run([foreign]);
assert.strictEqual(isolated.state.camera_view,null);
assert.strictEqual(isolated.state.camera_view_fresh,false);
assert.strictEqual(isolated.writes.length,0);
assert.strictEqual(isolated.images.length,0);
console.log('CAMERA_LOCAL_PASS: report preview/controls, session isolation, clocks, CSV, dashboard-independent mote labels, lost ACK');
