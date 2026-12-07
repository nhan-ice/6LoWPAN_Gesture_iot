/* Deterministic Cooja event fixtures; no camera, Java or simulator required. */
var assert=require('assert'),fs=require('fs'),path=require('path'),vm=require('vm');
var ctx={};vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname,'../tools/camera_latency.js'),'utf8'),ctx);
var CameraLatency=ctx.CameraLatency;
function frame(c,id,recognized,sim,mono,age) {
  age=age===undefined ? 25 : age;
  c.recordFrame({frame:id,recognized_ms:recognized,timestamp_ms:recognized+5,
    timing_source:'recognition'},sim,recognized+age,mono);
}
function event(c,line,mote,sim,mono,wall) {
  return c.consume(line,mote,sim,wall===undefined ? 1000000+mono : wall,mono);
}
function detect(c,trigger,number,target,trial,start,sim,mono) {
  return event(c,['CAM','DETECT',trigger,number,7,7,target,20,trial,start].join(','),2,sim,mono);
}
function apply(c,node,seq,trial,sim,mono,status,emitter,wall) {
  return event(c,['BTL','APPLY',node,seq,trial,2,0,0,50,0,1,50,0,2,
    status===undefined ? 0 : status].join(','),emitter===undefined ? node : emitter,sim,mono,wall);
}
function row(c,index) {
  var names=CameraLatency.csvHeader.split(','),values=c.csvRows()[index||0].split(','),out={};
  assert.strictEqual(values.length,names.length);
  names.forEach(function(name,i){out[name]=values[i];});return out;
}

// Five lights share one camera recognition. Their send/receive times are
// independent; a later light can receive before an earlier light's ACK.
var c=new CameraLatency('session-a');
frame(c,10,1000000,5000,100);
frame(c,22,1000600,5600,700);
assert(detect(c,22,6,3,1,10,5600,700));
assert.strictEqual(c.current.expected,5);
assert.strictEqual(c.current.start_frame,10);
assert.strictEqual(c.current.frame,22);
assert.strictEqual(c.current.timing_source,'recognition');
var offsets=[0,22,9,37,15],timeline=[];
for(var node=3;node<=7;node++) {
  (function(id,offset,seq){
    timeline.push({at:5605+offset,run:function(){return event(c,'BTL,SEND,'+seq+','+id+',1,2,0',2,5605+offset,705+offset);}});
    timeline.push({at:5625+offset,run:function(){return apply(c,id,seq,1,5625+offset,725+offset);}});
    timeline.push({at:5640+offset,run:function(){return event(c,'BTL,ACK,'+seq+','+id+',1,1,50,0,0',2,5640+offset,740+offset);}});
  })(node,offsets[node-3],node-2);
}
timeline.sort(function(a,b){return a.at-b.at;});
timeline.forEach(function(item){assert(item.run());});
for(node=3;node<=7;node++) {
  var offset=offsets[node-3];
  var n=c.current.nodes[node];
  assert.strictEqual(n.camera_to_node_ms,650+offset);
  assert.strictEqual(n.trigger_to_node_ms,50+offset);
  assert.strictEqual(n.input_to_node_sim_ms,625+offset);
  assert.strictEqual(n.network_ms,20);
  assert.strictEqual(n.rtt_ms,35);
  assert.strictEqual(n.hops,2);
}
assert.strictEqual(c.current.received,5);
assert.strictEqual(c.current.confirmed,5);
assert.strictEqual(c.current.measured,5);
assert.strictEqual(c.current.max_camera_to_node_ms,687);
assert(event(c,'CAM,RESULT,22,6,5,5',2,6900,2000));
assert(c.current.complete && c.justFinished);
assert.strictEqual(c.csvRows().length,5);
assert.strictEqual(row(c,4).camera_to_node_ms,'665.000');
assert.strictEqual(row(c,4).outcome,'received_confirmed');
assert(!event(c,'CAM,RESULT,22,6,5,5',2,6901,2001));
assert(!c.justFinished);

// New command resets prior results and selected target produces one row.
frame(c,30,1002000,7000,2100);
frame(c,42,1002600,7600,2700);
assert(detect(c,42,1,5,2,30,7600,2700));
assert.strictEqual(c.current.expected,1);
assert.strictEqual(c.current.received,0);
assert.strictEqual(c.current.max_camera_to_node_ms,null);
assert.strictEqual(c.csvRows().length,1);
assert.strictEqual(row(c).node,'5');
assert(!event(c,'BTL,SEND,6,3,2,2,0',2,7605,2705)); // wrong target
assert(!event(c,'BTL,SEND,6,5,3,2,0',2,7605,2705)); // wrong trial
assert(!event(c,'BTL,SEND,6,5,2,2,0',3,7605,2705)); // wrong emitter
assert(event(c,'BTL,SEND,6,5,2,2,0',2,7605,2705));
assert(!event(c,'BTL,SEND,7,5,2,2,0',2,7606,2706));
assert(!apply(c,5,7,2,7625,2725)); // wrong sequence
assert(!apply(c,5,6,3,7625,2725)); // wrong trial
assert(!apply(c,5,6,2,7625,2725,0,4)); // wrong emitting mote
assert(!apply(c,5,6,2,7625,2725,2)); // invalid application
assert(!event(c,'BTL,ACK,7,5,2,1,50,0,0',2,7640,2740));
assert(!event(c,'BTL,ACK,6,5,3,1,50,0,0',2,7640,2740));
assert(!event(c,'BTL,ACK,6,5,2,1,50,0,0',5,7640,2740));
assert(apply(c,5,6,2,7625,2725,1)); // first observed duplicate still proves reception
var original=JSON.stringify(c.current.nodes[5]);
assert(!apply(c,5,6,2,7630,2730,0));
assert.strictEqual(JSON.stringify(c.current.nodes[5]),original);
assert.strictEqual(c.current.received,1);
assert(event(c,'BTL,FAIL,6,5,2',2,8000,3100)); // response lost, receive log remains
assert(!event(c,'CAM,RESULT,43,1,0,1',2,8001,3101));
assert(!event(c,'CAM,RESULT,42,2,0,1',2,8001,3101));
assert(!event(c,'CAM,RESULT,42,1,0,1',3,8001,3101));
assert(event(c,'CAM,RESULT,42,1,0,1',2,8001,3101));
assert.strictEqual(c.current.confirmed,0);
assert.strictEqual(c.current.nodes[5].rtt_ms,null);
assert.strictEqual(row(c).outcome,'received_no_ack');
assert.strictEqual(row(c).rtt_ms,'');
assert.strictEqual(row(c).received,'1');

// ACK is not a receive timestamp. Never synthesize arrival from RTT/2.
var ackOnly=new CameraLatency('ack-only');
detect(ackOnly,1,1,3,1,0,100,100);
event(ackOnly,'BTL,SEND,1,3,1,2,0',2,110,110);
event(ackOnly,'BTL,ACK,1,3,1,1,50,0,0',2,140,140);
assert(!event(ackOnly,'BTL,ACK,1,3,1,1,50,0,0',2,150,150));
event(ackOnly,'CAM,RESULT,1,1,1,1',2,160,160);
assert.strictEqual(ackOnly.current.received,0);
assert.strictEqual(ackOnly.current.confirmed,1);
assert.strictEqual(ackOnly.current.nodes[3].rtt_ms,30);
var missing=row(ackOnly);
['recognized_ms','receive_sim_ms','receive_wall_ms','camera_to_node_ms',
 'trigger_to_node_ms','input_to_node_sim_ms','network_ms','hops'].forEach(function(key){
  assert.strictEqual(missing[key],'',key+' must be empty, not zero');
});
assert.strictEqual(missing.outcome,'confirmed_no_receive_log');
assert.strictEqual(missing.timing_source,'unknown');

// Old firmware retains trigger timing, but has no stable candidate anchor.
var old=new CameraLatency('old');
frame(old,8,2000,100,100,0);
event(old,'CAM,DETECT,8,1,1,0,3,20',2,100,100);
assert.strictEqual(old.current.trial,null);
assert.strictEqual(old.current.start_frame,null);
event(old,'BTL,SEND,1,3,9,2,0',2,110,110);
assert.strictEqual(old.current.trial,9);
apply(old,3,1,9,120,120);
assert.strictEqual(old.current.nodes[3].camera_to_node_ms,null);
assert.strictEqual(old.current.nodes[3].input_to_node_sim_ms,null);
assert.strictEqual(old.current.nodes[3].trigger_to_node_ms,20);
assert.strictEqual(old.current.nodes[3].network_ms,10);
assert.strictEqual(row(old).start_frame,'');

// Unknown frames do not turn a valid observed network delay into a false zero.
var unknown=new CameraLatency('no-frame');
detect(unknown,21,1,3,1,9,100,100);
event(unknown,'BTL,SEND,1,3,1,2,0',2,110,110);
apply(unknown,3,1,1,120,120);
assert.strictEqual(unknown.current.measured,0);
assert.strictEqual(unknown.current.max_camera_to_node_ms,null);
assert.strictEqual(unknown.current.nodes[3].trigger_to_node_ms,null);
assert.strictEqual(row(unknown).camera_to_node_ms,'');
assert.strictEqual(row(unknown).network_ms,'10.000');

// Valid frame zero and zero durations are preserved; publish fallback is named.
var zero=new CameraLatency('zero');
zero.recordFrame({frame:0,timestamp_ms:1000},0,1000,0);
detect(zero,0,1,3,1,0,0,0);
event(zero,'BTL,SEND,1,3,1,2,0',2,0,0);
apply(zero,3,1,1,0,0);
assert.strictEqual(zero.current.start_frame,0);
assert.strictEqual(zero.current.timing_source,'publish');
assert.strictEqual(zero.current.nodes[3].camera_to_node_ms,0);
assert.strictEqual(row(zero).camera_to_node_ms,'0.000');
assert.strictEqual(row(zero).start_frame,'0');
assert.strictEqual(CameraLatency.format(null),'');
assert.strictEqual(CameraLatency.format(undefined),'');
assert.strictEqual(CameraLatency.format(0),'0.000');

// Ring eviction cannot alias an older frame to a newly inserted frame.
var ring=new CameraLatency('ring');
for(var f=0;f<=1024;f++) frame(ring,f,100000+f,f,f,0);
assert.strictEqual(ring.frameOrder.length,1024);
assert.strictEqual(ring.frames[0],undefined);
detect(ring,1024,1,3,1,0,1024,1024);
event(ring,'BTL,SEND,1,3,1,2,0',2,1030,1030);
apply(ring,3,1,1,1040,1040);
assert.strictEqual(ring.current.nodes[3].camera_to_node_ms,null);
assert.strictEqual(ring.current.nodes[3].trigger_to_node_ms,16);
// An active command retains its anchor even if ongoing busy frames evict it.
var active=new CameraLatency('active');
frame(active,0,5000,0,0,0);detect(active,0,1,3,1,0,0,0);
for(f=1;f<=1024;f++) frame(active,f,5000+f,f,f,0);
event(active,'BTL,SEND,1,3,1,2,0',2,1025,1025);
apply(active,3,1,1,1030,1030);
assert.strictEqual(active.current.nodes[3].camera_to_node_ms,1030);
assert.strictEqual(active.current.nodes[3].input_to_node_sim_ms,1030);

// New sessions start empty even when frame/trial/sequence identifiers repeat.
var fresh=new CameraLatency('fresh');
assert.strictEqual(fresh.current,null);
assert.strictEqual(fresh.csvRows().length,0);
assert(!event(fresh,'BTL,ACK,1,3,1,1,50,0,0',2,100,100));
detect(fresh,0,1,3,1,0,100,100);
event(fresh,'BTL,SEND,1,3,1,2,0',2,110,110);
apply(fresh,3,1,1,120,120);
assert.strictEqual(row(fresh).session,'fresh');
assert.strictEqual(fresh.current.nodes[3].camera_to_node_ms,null);

// A wall-clock correction after ingest changes absolute receipt time only.
function jumped(wall) {
  var clock=new CameraLatency('clock');
  frame(clock,0,1000000,100,10,20);detect(clock,0,1,3,1,0,100,10);
  event(clock,'BTL,SEND,1,3,1,2,0',2,110,20);
  apply(clock,3,1,1,130,40,0,3,wall);
  return clock.current.nodes[3];
}
var forward=jumped(9000000),backward=jumped(100);
assert.strictEqual(forward.camera_to_node_ms,50);
assert.strictEqual(backward.camera_to_node_ms,50);
assert.strictEqual(forward.network_ms,backward.network_ms);
assert.strictEqual(backward.receive_wall_ms,100);
// Clock ordering cannot produce a negative duration.
var invalidClock=new CameraLatency('invalid-clock');
frame(invalidClock,0,1000,100,100,-20);
detect(invalidClock,0,1,3,1,0,100,100);
event(invalidClock,'BTL,SEND,1,3,1,2,0',2,110,110);
apply(invalidClock,3,1,1,120,120);
assert.strictEqual(invalidClock.current.nodes[3].camera_to_node_ms,null);
assert.strictEqual(invalidClock.elapsed({age_ms:0,mono_ms:100},99),null);
assert.strictEqual(invalidClock.delta(99,100),null);

console.log('CAMERA_LATENCY_PASS: per-node timing, stable hold, clocks, duplicate/correlation, lost ACK, missing metadata, sessions and CSV');
