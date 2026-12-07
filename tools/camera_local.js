/* Local files + Cooja's in-process mote input. No TCP/UDP host bridge.
 * Run through tools/run_camera_demo.sh so btl.camera.dir is set.
 */
TIMEOUT(86400000, dashboard.close(); log.log("CAMERA_SESSION_TIMEOUT\n"); log.testFailed());
var File=Java.type('java.io.File'), Files=Java.type('java.nio.file.Files');
var Standard=Java.type('java.nio.file.StandardCopyOption');
var OpenOption=Java.type('java.nio.file.StandardOpenOption');
var System=Java.type('java.lang.System');
var root=String(System.getProperty('btl.camera.dir',''));
if(!root) {log.log('Use tools/run_camera_demo.sh (missing local runtime directory)\n');log.testFailed();}
var dir=new File(root);dir.mkdirs();
var frameFile=new File(dir,'frame.json'), statusFile=new File(dir,'status.json');
var status={session:String(System.nanoTime()),state:'warming',number:0,result:null,lamps:{}};
status.report_dir=String(dir.getAbsolutePath());
status.stats={commands:0,acks:0,failed:0,completed_gestures:0,completed_commands:0,completed_acks:0};
var latency=new CameraLatency(status.session);
var csvFile=new File(dir,'latency-'+status.session+'.csv');
status.latency_file=String(csvFile.getName());
Files.write(csvFile.toPath(),new java.lang.String(CameraLatency.csvHeader+'\n').getBytes('UTF-8'));
var AtomicReference=Java.type('java.util.concurrent.atomic.AtomicReference');
var ConcurrentQueue=Java.type('java.util.concurrent.ConcurrentLinkedQueue');
var controls=new ConcurrentQueue(),controlCamera=new AtomicReference();
var cameraView=new CameraViewMailbox(dir,status.session,function(message) {log.log('CAMERA_VIEW_WARNING,'+message+'\n');});
var dashboard=new CameraDashboard(sim,function(message) {log.log('CAMERA_DASHBOARD_WARNING,'+message+'\n');},function(action,shownCameraSession) {
  var cameraSession=shownCameraSession===undefined ? controlCamera.get() : shownCameraSession;
  if(cameraSession!==null) controls.offer(new java.lang.String(String(cameraSession)+','+String(action)));
});
var edge=null,serial=null,ready=false,lastFrame=-1,lastFresh=0,staleSent=false;
function appendLatency() {
  var rows=latency.csvRows();
  Files.write(csvFile.toPath(),new java.lang.String(rows.join('\n')+'\n').getBytes('UTF-8'),
    Java.to([OpenOption.CREATE,OpenOption.APPEND],'java.nio.file.OpenOption[]'));
  for(var i=0;i<rows.length;i++) log.log('LATENCY,'+rows[i]+'\n');
}
function writeStatus() {
  status.timestamp_ms=Number(System.currentTimeMillis());
  var tmp=new File(dir,'status.tmp');
  Files.write(tmp.toPath(),new java.lang.String(JSON.stringify(status)).getBytes('UTF-8'));
  Files.move(tmp.toPath(),statusFile.toPath(),Java.to([Standard.REPLACE_EXISTING,Standard.ATOMIC_MOVE],'java.nio.file.CopyOption[]'));
  dashboard.update(status);
}
function integer(v,min,max) {return typeof v==='number' && isFinite(v) && Math.floor(v)===v && v>=min && v<=max;}
function bitCount(mask) {var n=0;while(mask) {n+=mask&1;mask>>=1;}return n;}
function pollCamera(simMs) {
  var now=Number(System.currentTimeMillis());
  // Camera images and controls belong to the report UI. Only frame.json feeds
  // Edge and the existing gate/timing path.
  var preview=cameraView.poll(now);
  status.camera_view=preview.view;status.camera_view_fresh=preview.fresh===true;
  controlCamera.set(preview.fresh && preview.view ? new java.lang.String(preview.view.camera_session) : null);
  if(preview.image!==null && preview.view) dashboard.updatePreview(preview.image,preview.view.camera_session,preview.view.frame);
  var control=controls.peek();
  if(control!==null) {
    var pieces=String(control).split(',');
    if(!preview.fresh || !preview.view || pieces[0]!==preview.view.camera_session) controls.poll();
    else if(cameraView.control(pieces[1],now)) controls.poll();
  }
  try {
    if(ready && frameFile.isFile() && frameFile.length()<2048) {
      var f=JSON.parse(String(new java.lang.String(Files.readAllBytes(frameFile.toPath()),'UTF-8')));
      var valid=f.session===status.session && integer(f.frame,0,2147483647) &&
        integer(f.timestamp_ms,0,9007199254740991) && now-f.timestamp_ms>=-200 && now-f.timestamp_ms<=500 &&
        (f.recognized_ms===undefined || (integer(f.recognized_ms,0,9007199254740991) &&
          now-f.recognized_ms>=-200 && now-f.recognized_ms<=500)) &&
        integer(f.present,0,1) && integer(f.right,0,31) && integer(f.left,0,31) &&
        (f.target===0 || integer(f.target,3,7)) && integer(f.step,1,100) &&
        (f.present===1 || (f.right===0 && f.left===0));
      if(valid && f.frame>lastFrame) {
        var injectedWall=Number(System.currentTimeMillis()),injectedMono=Number(System.nanoTime())/1000000;
        serial.writeString('F,'+f.frame+','+f.present+','+f.right+','+f.left+','+f.target+','+f.step);
        latency.recordFrame(f,simMs,injectedWall,injectedMono);
        lastFrame=f.frame;status.last_frame=lastFrame;lastFresh=injectedWall;staleSent=false;
        status.camera={frame:f.frame,present:f.present,right:f.right,left:f.left,
          count_a:bitCount(f.right),count_b:bitCount(f.left),total:bitCount(f.right)+bitCount(f.left),
          recognized_ms:f.recognized_ms===undefined ? f.timestamp_ms : f.recognized_ms,
          ai_ms:integer(f.ai_ms,0,60000) ? f.ai_ms : null,input_sim_ms:simMs};
      }
    }
  } catch(e) { /* An incomplete/invalid frame cannot cause a command. */ }
  // Do not inject synthetic zeroes on an outage: that could re-arm a held sign.
  status.input_fresh=lastFresh>0 && now-lastFresh<=500;
  writeStatus();
}
writeStatus();
log.log('LATENCY_CSV,'+String(csvFile.getAbsolutePath())+'\n');
log.log('LATENCY_HEADER,'+CameraLatency.csvHeader+'\n');
GENERATE_MSG(50,'LOCAL_CAMERA_POLL');
while(true) {
  YIELD();
  // Capture the observation before writing logs or refreshing labels.
  var eventWallMs=Number(System.currentTimeMillis()),eventMonoMs=Number(System.nanoTime())/1000000;
  var eventSimMs=Number(time)/1000;
  var line=String(msg).replace(/[\r\n]+$/,'');
  if(line==='LOCAL_CAMERA_POLL') {
    pollCamera(eventSimMs);GENERATE_MSG(50,'LOCAL_CAMERA_POLL');continue;
  }
  var start=line.indexOf('BTL,');
  if(start<0) start=line.indexOf('CAM,');
  if(start<0) continue;
  line=line.substring(start);
  log.log('EVT,'+eventSimMs.toFixed(3)+','+id+','+line+'\n');
  var a=line.split(',');
  var timingChanged=latency.consume(line,Number(id),eventSimMs,eventWallMs,eventMonoMs);
  if(timingChanged) {
    status.latency=latency.current;
    if(latency.justFinished) appendLatency();
  }
  if(line==='CAM,READY' && Number(id)===2 && !ready) {
    edge=mote;serial=edge.getInterfaces().getLog();ready=true;status.state='ready';
    sim.setSpeedLimit(java.lang.Double.valueOf(1.0));
    writeStatus();
  }
  if(a[0]==='CAM' && a[1]==='DETECT' && timingChanged) {
    status.state='busy';status.number=+a[3];status.result=null;
  }
  if(a[0]==='CAM' && a[1]==='INPUT' && Number(id)===2 && a.length===8 &&
     integer(+a[2],0,2147483647) && integer(+a[3],0,1) && integer(+a[4],0,31) && integer(+a[5],0,31) &&
     latency.frames[+a[2]] && (!status.edge_input || +a[2]>status.edge_input.frame)) {
    status.edge_input={frame:+a[2],present:+a[3],right:+a[4],left:+a[5],
      count_a:bitCount(+a[4]),count_b:bitCount(+a[5]),total:bitCount(+a[4])+bitCount(+a[5]),
      received_sim_ms:eventSimMs};
  }
  if(a[0]==='BTL' && a[1]==='STATE' && a.length===6 && Number(id)===+a[2] && Number(id)>=3 && Number(id)<=7 &&
     integer(+a[3],0,1) && integer(+a[4],0,100) && integer(+a[5],0,2)) {
    status.lamps[a[2]]={on:+a[3],brightness:+a[4],mode:+a[5]};
  }
  if(a[0]==='BTL' && a[1]==='APPLY' && timingChanged) {
    status.lamps[a[2]]={on:+a[10],brightness:+a[11],mode:+a[12]};
  }
  if(a[0]==='BTL' && a[1]==='ACK' && timingChanged) {
    status.lamps[a[3]]={on:+a[5],brightness:+a[6],mode:+a[7]};
    status.stats.acks++;
  }
  if(a[0]==='BTL' && a[1]==='SEND' && timingChanged) status.stats.commands++;
  if(a[0]==='BTL' && a[1]==='FAIL' && timingChanged) status.stats.failed++;
  if(latency.justFinished) {
    status.state='ready';status.result={frame:+a[2],number:+a[3],confirmed:+a[4],expected:+a[5]};
    status.stats.completed_gestures++;
    status.stats.completed_commands+=latency.current.expected;
    status.stats.completed_acks+=latency.current.confirmed;
  }
  if(a[0]==='BTL' && a[1]==='FATAL') {status.state='error';status.error=line;writeStatus();log.testFailed();}
  writeStatus();
  if(latency.justFinished && System.getProperty('btl.camera.test_results')!==null) {
    var expectedResults=+String(System.getProperty('btl.camera.test_results'));
    status.test_results=(status.test_results||0)+1;writeStatus();
    if(status.test_results>=expectedResults) {log.log('CAMERA_INPUT_TEST_COMPLETE\n');log.testOK();}
  }
}
