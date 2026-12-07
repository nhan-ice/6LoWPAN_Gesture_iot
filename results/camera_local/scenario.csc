<?xml version='1.0' encoding='UTF-8'?>
<simconf><simulation><title>BTL integrated Contiki3 multihop load0 seed101</title><randomseed>101</randomseed><motedelay_us>1000</motedelay_us><radiomedium>org.contikios.cooja.radiomediums.UDGM<transmitting_range>50.0</transmitting_range><interference_range>60.0</interference_range><success_ratio_tx>1.0</success_ratio_tx><success_ratio_rx>1.0</success_ratio_rx></radiomedium><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btlroot</identifier><description>RPL root</description><source EXPORT="discard">[CONFIG_DIR]/../../firmware/rpl-root.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make rpl-root.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btledge</identifier><description>Flexible fingers + CoAP client</description><source EXPORT="discard">[CONFIG_DIR]/../../firmware/edge-camera.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make edge-camera.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btllight</identifier><description>Light /light/cmd</description><source EXPORT="discard">[CONFIG_DIR]/../../firmware/light-stub.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make light-stub.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><mote><interface_config>org.contikios.cooja.interfaces.Position<x>40.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>1</id></interface_config><motetype_identifier>btlroot</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>0.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>2</id></interface_config><motetype_identifier>btledge</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>80.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>3</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>120.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>4</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>160.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>5</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>80.0</x><y>90.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>6</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>120.0</x><y>90.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>7</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote></simulation><plugin>org.contikios.cooja.plugins.SimControl<width>300</width><height>180</height><location_x>0</location_x><location_y>0</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.Visualizer<plugin_config><skin>org.contikios.cooja.plugins.skins.IDVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.LEDVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.UDGMVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.AddressVisualizerSkin</skin></plugin_config><width>750</width><height>340</height><location_x>300</location_x><location_y>0</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.LogListener<width>1050</width><height>320</height><location_x>0</location_x><location_y>345</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.ScriptRunner<plugin_config><script>/* Local files + Cooja's in-process mote input. No TCP/UDP host bridge.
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
function integer(v,min,max) {return typeof v==='number' &amp;&amp; isFinite(v) &amp;&amp; Math.floor(v)===v &amp;&amp; v&gt;=min &amp;&amp; v&lt;=max;}
function pollCamera() {
  var now=Number(System.currentTimeMillis());
  try {
    if(frameFile.isFile() &amp;&amp; frameFile.length()&lt;2048) {
      var f=JSON.parse(String(new java.lang.String(Files.readAllBytes(frameFile.toPath()),'UTF-8')));
      var valid=f.session===status.session &amp;&amp; integer(f.frame,0,2147483647) &amp;&amp;
        integer(f.timestamp_ms,0,9007199254740991) &amp;&amp; now-f.timestamp_ms&gt;=-200 &amp;&amp; now-f.timestamp_ms&lt;=500 &amp;&amp;
        integer(f.present,0,1) &amp;&amp; integer(f.right,0,31) &amp;&amp; integer(f.left,0,31) &amp;&amp;
        (f.target===0 || integer(f.target,3,7)) &amp;&amp; integer(f.step,1,100) &amp;&amp;
        (f.present===1 || (f.right===0 &amp;&amp; f.left===0));
      if(valid &amp;&amp; f.frame&gt;lastFrame) {
        lastFrame=f.frame;status.last_frame=lastFrame;lastFresh=now;staleSent=false;
        serial.writeString('F,'+f.frame+','+f.present+','+f.right+','+f.left+','+f.target+','+f.step);
      }
    }
  } catch(e) { /* An incomplete/invalid frame cannot cause a command. */ }
  // Do not inject synthetic zeroes on an outage: that could re-arm a held sign.
  status.input_fresh=lastFresh&gt;0 &amp;&amp; now-lastFresh&lt;=500;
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
  if(start&lt;0) start=line.indexOf('CAM,');
  if(start&lt;0) continue;
  line=line.substring(start);
  log.log('EVT,'+(Number(time)/1000).toFixed(3)+','+id+','+line+'\n');
  var a=line.split(',');
  if(line==='CAM,READY') {
    edge=mote;serial=edge.getInterfaces().getLog();ready=true;status.state='ready';
    sim.setSpeedLimit(java.lang.Double.valueOf(1.0));
    writeStatus();GENERATE_MSG(50,'LOCAL_CAMERA_POLL');
  }
  if(a[0]==='CAM' &amp;&amp; a[1]==='DETECT') {
    status.state='busy';status.number=+a[3];status.result=null;
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='ACK') {
    status.lamps[a[3]]={on:+a[5],brightness:+a[6],mode:+a[7]};
  }
  if(a[0]==='CAM' &amp;&amp; a[1]==='RESULT') {
    status.state='ready';status.result={frame:+a[2],number:+a[3],confirmed:+a[4],expected:+a[5]};
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='FATAL') {status.state='error';status.error=line;writeStatus();log.testFailed();}
  writeStatus();
  if(a[0]==='CAM' &amp;&amp; a[1]==='RESULT' &amp;&amp; System.getProperty('btl.camera.test_results')!==null) {
    var expectedResults=+String(System.getProperty('btl.camera.test_results'));
    status.test_results=(status.test_results||0)+1;writeStatus();
    if(status.test_results&gt;=expectedResults) {log.log('CAMERA_INPUT_TEST_COMPLETE\n');log.testOK();}
  }
}
</script><active>true</active></plugin_config><width>750</width><height>450</height><location_x>100</location_x><location_y>100</location_y><z>2</z></plugin></simconf>