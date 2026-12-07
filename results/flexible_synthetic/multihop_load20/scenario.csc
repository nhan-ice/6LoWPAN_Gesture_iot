<?xml version='1.0' encoding='UTF-8'?>
<simconf><simulation><title>BTL integrated Contiki3 multihop load20 seed101</title><randomseed>101</randomseed><motedelay_us>1000</motedelay_us><radiomedium>org.contikios.cooja.radiomediums.UDGM<transmitting_range>50.0</transmitting_range><interference_range>60.0</interference_range><success_ratio_tx>1.0</success_ratio_tx><success_ratio_rx>1.0</success_ratio_rx></radiomedium><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btlroot</identifier><description>RPL root</description><source EXPORT="discard">[CONFIG_DIR]/../../../firmware/rpl-root.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make rpl-root.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=20 TEST_TRIALS=30 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0 MODERN_GCC=1</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btledge</identifier><description>Flexible fingers + CoAP client</description><source EXPORT="discard">[CONFIG_DIR]/../../../firmware/edge-mock.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make edge-mock.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=20 TEST_TRIALS=30 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0 MODERN_GCC=1</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btllight</identifier><description>Light /light/cmd</description><source EXPORT="discard">[CONFIG_DIR]/../../../firmware/light-stub.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make light-stub.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=20 TEST_TRIALS=30 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0 MODERN_GCC=1</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><motetype>org.contikios.cooja.contikimote.ContikiMoteType<identifier>btltraffic</identifier><description>Background UDP</description><source EXPORT="discard">[CONFIG_DIR]/../../../firmware/traffic.c</source><commands EXPORT="discard">make btl-clean-objects TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki
make traffic.cooja TARGET=cooja CONTIKI=/workspace/scratch/a02f8d86b589/work/integration/runtime/contiki BG_PPS=20 TEST_TRIALS=30 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0 MODERN_GCC=1</commands><moteinterface>org.contikios.cooja.interfaces.Position</moteinterface><moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface><moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface><moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface><moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface><symbols>false</symbols></motetype><mote><interface_config>org.contikios.cooja.interfaces.Position<x>40.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>1</id></interface_config><motetype_identifier>btlroot</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>0.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>2</id></interface_config><motetype_identifier>btledge</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>80.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>3</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>120.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>4</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>160.0</x><y>50.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>5</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>80.0</x><y>90.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>6</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>120.0</x><y>90.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>7</id></interface_config><motetype_identifier>btllight</motetype_identifier></mote><mote><interface_config>org.contikios.cooja.interfaces.Position<x>160.0</x><y>90.0</y><z>0.0</z></interface_config><interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>8</id></interface_config><motetype_identifier>btltraffic</motetype_identifier></mote></simulation><plugin>org.contikios.cooja.plugins.SimControl<width>300</width><height>180</height><location_x>0</location_x><location_y>0</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.Visualizer<plugin_config><skin>org.contikios.cooja.plugins.skins.IDVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.LEDVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.UDGMVisualizerSkin</skin><skin>org.contikios.cooja.plugins.skins.AddressVisualizerSkin</skin></plugin_config><width>750</width><height>340</height><location_x>300</location_x><location_y>0</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.LogListener<width>1050</width><height>320</height><location_x>0</location_x><location_y>345</location_y><z>0</z></plugin><plugin>org.contikios.cooja.plugins.ScriptRunner<plugin_config><script>/* Runs inside the Contiki 3.0 Cooja Simulation Script Editor.
 * time is GLOBAL simulation time in MICROSECONDS. No wall-clock Date.now().
 */
TIMEOUT(7200000, log.log("INCOMPLETE,timeout_before_DONE\n"); log.testFailed());
var trials={}, commands={}, cm=[], ackTimes=[], applyTimes=[], e2eTimes=[];
var cfg=[], stateErrors=0, done=false, rawLines=0;
for(var i=0;i&lt;7;i++){cm[i]=[];for(var j=0;j&lt;7;j++)cm[i][j]=0;}
function stats(a){
  if(!a.length)return "NA,NA,NA";
  a.sort(function(x,y){return x-y;});var sum=0;
  for(var k=0;k&lt;a.length;k++)sum+=a[k];
  return (sum/a.length).toFixed(3)+","+a[Math.ceil(a.length*0.95)-1].toFixed(3)+","+a[a.length-1].toFixed(3);
}
function rate(n,d){return d ? (100*n/d).toFixed(3) : "NA";}
function consume(line,t){
  var a=line.split(","), kind=a[1],key,c,g;
  if(kind=="FATAL"){log.log("INCOMPLETE,"+line+"\n");log.testFailed();return;}
  if(kind=="CFG"){cfg=a.slice(2);return;}
  if(kind=="BEGIN")trials[a[2]]={begin:t,truth:+a[3],pred:0,ok:0};
  if(kind=="GESTURE"){
    g=trials[a[2]];if(!g)return;g.pred=+a[4];g.recognition=t;cm[+a[3]][+a[4]]++;
  }
  if(kind=="SEND"){
    key=a[2]+":"+a[3];commands[key]={send:t,trial:a[4],op:+a[5],arg:+a[6],target:+a[3]};
  }
  if(kind=="APPLY"){
    key=a[3]+":"+a[2];c=commands[key];if(!c)return;
    // node seq trial op arg old_on old_bri old_mode on bri mode hops status
    var status=+a[14],on=+a[7],bri=+a[8],mode=+a[9];
    if(status==0){
      if(+a[5]==1)on=0;if(+a[5]==2)on=1;
      if(+a[5]==3)bri=Math.min(100,bri+(+a[6]));
      if(+a[5]==4)bri=Math.max(0,bri-(+a[6]));
      if(+a[5]==5)mode=(mode+1)%3;if(+a[5]==6)on=1-on;
    }
    if(on!=+a[10] || bri!=+a[11] || mode!=+a[12]){stateErrors++;c.invalid=true;}
    if(c.apply===undefined){c.apply=t;c.hops=+a[13];}
    c.state=[+a[10],+a[11],+a[12]];
  }
  if(kind=="ACK"){
    c=commands[a[2]+":"+a[3]];if(!c)return;
    if(c.ack===undefined)c.ack=t;
    if(c.state &amp;&amp; (c.state[0]!=+a[5] || c.state[1]!=+a[6] || c.state[2]!=+a[7])){
      stateErrors++;c.invalid=true;
    }
    trials[c.trial].lastAck=t;
  }
  if(kind=="FAIL"){c=commands[a[2]+":"+a[3]];if(c)c.fail=t;}
  if(kind=="END"){
    g=trials[a[2]];if(g){g.end=t;g.ok=+a[5];}
  }
  if(kind=="DONE")done=true;
}
function finish(){
  var count=0,correct=0,endOK=0,groups=0,groupOK=0,ns=0,na=0,np=0,late=0;
  var key,c,g,hops={},targetStats={};
  for(key in commands){
    c=commands[key];ns++;
    if(!targetStats[c.target])targetStats[c.target]={n:0,a:0,h:[]};
    targetStats[c.target].n++;
    if(c.apply!==undefined &amp;&amp; !c.invalid){np++;applyTimes.push(c.apply-c.send);}
    if(c.ack!==undefined &amp;&amp; !c.invalid){na++;ackTimes.push(c.ack-c.send);targetStats[c.target].a++;}
    if(c.apply!==undefined &amp;&amp; c.ack===undefined)late++;
    if(c.hops!==undefined){hops[c.hops]=(hops[c.hops]||0)+1;targetStats[c.target].h.push(c.hops);}
  }
  for(key in trials){
    g=trials[key];count++;if(g.truth==g.pred)correct++;
    var complete=g.ok==1 &amp;&amp; g.end!==undefined;
    for(var ck in commands)if(commands[ck].trial==key &amp;&amp; commands[ck].invalid)complete=false;
    if(complete &amp;&amp; g.truth==g.pred){endOK++;if(g.lastAck!==undefined)e2eTimes.push(g.lastAck-g.begin);}
    if(g.truth==6){groups++;if(complete &amp;&amp; g.pred==6)groupOK++;}
  }
  log.log("SUMMARY,complete,"+done+",trials,"+count+",mock,"+cfg[4]+"\n");
  log.log("SUMMARY,recognition_accuracy_pct,"+(+cfg[4] ? "NA_MOCK" : rate(correct,count))+"\n");
  log.log("SUMMARY,commands,"+ns+",confirmed,"+na+",applied,"+np+",applied_without_ack,"+late+"\n");
  log.log("SUMMARY,confirmed_success_pct,"+rate(na,ns)+",applied_pct,"+rate(np,ns)+"\n");
  log.log("SUMMARY,correct_gesture_all_confirmed_pct,"+(+cfg[4] ? "NA_MOCK" : rate(endOK,count))+"\n");
  log.log("SUMMARY,group_success_pct,"+rate(groupOK,groups)+",state_errors,"+stateErrors+"\n");
  log.log("METRIC,mean_ms,p95_ms,max_ms\nRTT,"+stats(ackTimes)+"\nAPPLY_DELAY,"+stats(applyTimes)+"\nE2E_SUCCESS,"+stats(e2eTimes)+"\n");
  log.log("CONFUSION,true,pred0,pred1,pred2,pred3,pred4,pred5,pred6\n");
  for(var k=1;k&lt;=6;k++)log.log("CM,"+k+","+cm[k].join(",")+"\n");
  for(key in hops)log.log("HOPS,"+key+","+hops[key]+"\n");
  for(key in targetStats){var v=targetStats[key];log.log("TARGET,"+key+","+v.n+","+v.a+","+rate(v.a,v.n)+",hops="+v.h.join("/")+"\n");}
  // testOK means complete collection and valid state transitions, NOT 100% delivery.
  if(done &amp;&amp; count==+cfg[1] &amp;&amp; stateErrors==0)log.testOK();else log.testFailed();
}
while(true){
  YIELD();
  var text=String(msg), start=text.indexOf("BTL,");
  if(start&gt;=0){
    var line=text.substring(start).replace(/[\r\n]+$/,"");
    var milliseconds=Number(time)/1000;
    log.log("EVT,"+milliseconds.toFixed(3)+","+id+","+line+"\n");
    consume(line,milliseconds);rawLines++;
    if(done)finish();
  }
}
</script><active>true</active></plugin_config><width>750</width><height>450</height><location_x>100</location_x><location_y>100</location_y><z>2</z></plugin></simconf>