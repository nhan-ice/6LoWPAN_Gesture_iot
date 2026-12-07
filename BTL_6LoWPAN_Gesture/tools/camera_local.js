/* Local files + Cooja's in-process mote input. No TCP/UDP host bridge.
 * Run through tools/run_camera_demo.sh so btl.camera.dir is set.
 */
TIMEOUT(86400000, log.log("CAMERA_SESSION_TIMEOUT\n"); log.testFailed());
var File=Java.type('java.io.File'), Files=Java.type('java.nio.file.Files');
var Standard=Java.type('java.nio.file.StandardCopyOption');
var System=Java.type('java.lang.System');
var root=String(System.getProperty('btl.camera.dir',''));
if(!root) {log.log('Use tools/run_camera_demo.sh (missing local runtime directory)\n');log.testFailed();}
var dir=new File(root);dir.mkdirs();
var frameFile=new File(dir,'frame.json'), statusFile=new File(dir,'status.json');
var status={session:String(System.nanoTime()),state:'warming',number:0,result:null,lamps:{}};
var edge=null,serial=null,ready=false,lastFrame=-1,lastFresh=0,staleSent=false;
function writeStatus() {
  status.timestamp_ms=Number(System.currentTimeMillis());
  var tmp=new File(dir,'status.tmp');
  Files.write(tmp.toPath(),new java.lang.String(JSON.stringify(status)).getBytes('UTF-8'));
  Files.move(tmp.toPath(),statusFile.toPath(),Java.to([Standard.REPLACE_EXISTING,Standard.ATOMIC_MOVE],'java.nio.file.CopyOption[]'));
}
function integer(v,min,max) {return typeof v==='number' && isFinite(v) && Math.floor(v)===v && v>=min && v<=max;}
function pollCamera() {
  var now=Number(System.currentTimeMillis());
  try {
    if(frameFile.isFile() && frameFile.length()<2048) {
      var f=JSON.parse(String(new java.lang.String(Files.readAllBytes(frameFile.toPath()),'UTF-8')));
      var valid=f.session===status.session && integer(f.frame,0,2147483647) &&
        integer(f.timestamp_ms,0,9007199254740991) && now-f.timestamp_ms>=-200 && now-f.timestamp_ms<=500 &&
        integer(f.present,0,1) && integer(f.right,0,31) && integer(f.left,0,31) &&
        (f.target===0 || integer(f.target,3,7)) && integer(f.step,1,100) &&
        (f.present===1 || (f.right===0 && f.left===0));
      if(valid && f.frame>lastFrame) {
        lastFrame=f.frame;status.last_frame=lastFrame;lastFresh=now;staleSent=false;
        serial.writeString('F,'+f.frame+','+f.present+','+f.right+','+f.left+','+f.target+','+f.step);
      }
    }
  } catch(e) { /* An incomplete/invalid frame cannot cause a command. */ }
  // Do not inject synthetic zeroes on an outage: that could re-arm a held sign.
  status.input_fresh=lastFresh>0 && now-lastFresh<=500;
  writeStatus();
}
writeStatus();
while(true) {
  YIELD();
  var line=String(msg).replace(/[\r\n]+$/,'');
  if(line==='LOCAL_CAMERA_POLL') {
    pollCamera();GENERATE_MSG(50,'LOCAL_CAMERA_POLL');continue;
  }
  var start=line.indexOf('BTL,');
  if(start<0) start=line.indexOf('CAM,');
  if(start<0) continue;
  line=line.substring(start);
  log.log('EVT,'+(Number(time)/1000).toFixed(3)+','+id+','+line+'\n');
  var a=line.split(',');
  if(line==='CAM,READY') {
    edge=mote;serial=edge.getInterfaces().getLog();ready=true;status.state='ready';
    sim.setSpeedLimit(java.lang.Double.valueOf(1.0));
    writeStatus();GENERATE_MSG(50,'LOCAL_CAMERA_POLL');
  }
  if(a[0]==='CAM' && a[1]==='DETECT') {
    status.state='busy';status.number=+a[3];status.result=null;
  }
  if(a[0]==='BTL' && a[1]==='ACK') {
    status.lamps[a[3]]={on:+a[5],brightness:+a[6],mode:+a[7]};
  }
  if(a[0]==='CAM' && a[1]==='RESULT') {
    status.state='ready';status.result={frame:+a[2],number:+a[3],confirmed:+a[4],expected:+a[5]};
  }
  if(a[0]==='BTL' && a[1]==='FATAL') {status.state='error';status.error=line;writeStatus();log.testFailed();}
  writeStatus();
  if(a[0]==='CAM' && a[1]==='RESULT' && System.getProperty('btl.camera.test_results')!==null) {
    var expectedResults=+String(System.getProperty('btl.camera.test_results'));
    status.test_results=(status.test_results||0)+1;writeStatus();
    if(status.test_results>=expectedResults) {log.log('CAMERA_INPUT_TEST_COMPLETE\n');log.testOK();}
  }
}
