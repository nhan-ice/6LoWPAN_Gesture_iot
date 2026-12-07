<?xml version="1.0" encoding="UTF-8"?>
<simconf>
  <simulation>
    <title>BTL integrated Contiki3 multihop load0 seed101</title>
    <speedlimit>1.0</speedlimit>
    <randomseed>101</randomseed>
    <motedelay_us>1000</motedelay_us>
    <radiomedium>
      org.contikios.cooja.radiomediums.UDGM
      <transmitting_range>50.0</transmitting_range>
      <interference_range>60.0</interference_range>
      <success_ratio_tx>1.0</success_ratio_tx>
      <success_ratio_rx>1.0</success_ratio_rx>
    </radiomedium>
    <events>
      <logoutput>40000</logoutput>
    </events>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <identifier>mtype926</identifier>
      <description>RPL root</description>
      <source>[CONTIKI_DIR]/examples/BTL_6LoWPAN_Gesture/firmware/rpl-root.c</source>
      <commands>make btl-clean-objects TARGET=cooja CONTIKI=/home/user/contiki
make rpl-root.cooja TARGET=cooja CONTIKI=/home/user/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface>
      <symbols>false</symbols>
    </motetype>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <identifier>mtype536</identifier>
      <description>Flexible fingers + CoAP client</description>
      <source>[CONTIKI_DIR]/examples/BTL_6LoWPAN_Gesture/firmware/edge-camera.c</source>
      <commands>make btl-clean-objects TARGET=cooja CONTIKI=/home/user/contiki
make edge-camera.cooja TARGET=cooja CONTIKI=/home/user/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface>
      <symbols>false</symbols>
    </motetype>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <identifier>mtype224</identifier>
      <description>Light /light/cmd</description>
      <source>[CONTIKI_DIR]/examples/BTL_6LoWPAN_Gesture/firmware/light-stub.c</source>
      <commands>make btl-clean-objects TARGET=cooja CONTIKI=/home/user/contiki
make light-stub.cooja TARGET=cooja CONTIKI=/home/user/contiki BG_PPS=0 TEST_TRIALS=60 DATA_SEED=2026 NOISE_LEVEL=10 MOCK_COMMANDS=0 TRACE_SAMPLES=0</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.RimeAddress</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.Mote2MoteRelations</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.MoteAttributes</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiIPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiLED</moteinterface>
      <symbols>false</symbols>
    </motetype>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>77.8529411764706</x>
        <y>80.08823529411764</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>1</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype926</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>71.5</x>
        <y>99.01470588235296</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>2</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype536</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>79.67647058823529</x>
        <y>88.82352941176468</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>3</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype224</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>107.86764705882352</x>
        <y>77.98529411764704</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>4</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype224</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>115.3529411764706</x>
        <y>87.8529411764706</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>5</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype224</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>98.27941176470588</x>
        <y>96.30882352941177</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>6</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype224</motetype_identifier>
    </mote>
    <mote>
      <interface_config>
        org.contikios.cooja.interfaces.Position
        <x>121.13235294117646</x>
        <y>95.5</y>
        <z>0.0</z>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiMoteID
        <id>7</id>
      </interface_config>
      <interface_config>
        org.contikios.cooja.contikimote.interfaces.ContikiRadio
        <bitrate>250.0</bitrate>
      </interface_config>
      <motetype_identifier>mtype224</motetype_identifier>
    </mote>
  </simulation>
  <plugin>
    org.contikios.cooja.plugins.SimControl
    <width>300</width>
    <z>2</z>
    <height>180</height>
    <location_x>1421</location_x>
    <location_y>338</location_y>
  </plugin>
  <plugin>
    org.contikios.cooja.plugins.Visualizer
    <plugin_config>
      <moterelations>true</moterelations>
      <skin>org.contikios.cooja.plugins.skins.IDVisualizerSkin</skin>
      <skin>org.contikios.cooja.plugins.skins.LEDVisualizerSkin</skin>
      <skin>org.contikios.cooja.plugins.skins.UDGMVisualizerSkin</skin>
      <skin>org.contikios.cooja.plugins.skins.AttributeVisualizerSkin</skin>
      <viewport>6.181818181818182 0.0 0.0 6.181818181818182 -326.5454545454545 -471.7272727272726</viewport>
    </plugin_config>
    <width>557</width>
    <z>0</z>
    <height>228</height>
    <location_x>1295</location_x>
    <location_y>1</location_y>
  </plugin>
  <plugin>
    org.contikios.cooja.plugins.LogListener
    <plugin_config>
      <filter />
      <formatted_time />
      <coloring />
    </plugin_config>
    <width>581</width>
    <z>1</z>
    <height>252</height>
    <location_x>1294</location_x>
    <location_y>245</location_y>
  </plugin>
  <plugin>
    org.contikios.cooja.plugins.ScriptRunner
    <plugin_config>
      <script>/* ES5: shared by Cooja/Nashorn and the host regression tests.
 * Wall durations use a host monotonic clock after mailbox ingestion; simulation
 * durations use Cooja's global event time. Never subtract the two clock domains.
 */
function CameraLatency(session) {
  this.session=session;
  this.frames={};this.frameOrder=[];this.current=null;this.justFinished=false;
}
CameraLatency.prototype.recordFrame=function(f,simMs,wallMs,monoMs) {
  if(this.frames[f.frame]) return;
  var recognition=typeof f.recognized_ms==='number' &amp;&amp; isFinite(f.recognized_ms);
  var stamp=recognition ? f.recognized_ms : f.timestamp_ms;
  this.frames[f.frame]={sim_ms:simMs,mono_ms:monoMs,recognized_ms:stamp,
    age_ms:wallMs-stamp,timing_source:recognition &amp;&amp; f.timing_source==='recognition' ? 'recognition' : 'publish'};
  this.frameOrder.push(f.frame);
  if(this.frameOrder.length&gt;1024) delete this.frames[this.frameOrder.shift()];
};
CameraLatency.prototype.elapsed=function(anchor,monoMs) {
  if(!anchor || anchor.age_ms&lt;0 || monoMs&lt;anchor.mono_ms) return null;
  return anchor.age_ms+monoMs-anchor.mono_ms;
};
CameraLatency.prototype.delta=function(end,start) {
  return typeof start==='number' &amp;&amp; end&gt;=start ? end-start : null;
};
CameraLatency.prototype.consume=function(line,emitter,simMs,wallMs,monoMs) {
  this.justFinished=false;
  var a=line.split(','),c=this.current,n,first,last,i,start,trigger;
  if(a[0]==='CAM' &amp;&amp; a[1]==='DETECT' &amp;&amp; emitter===2) {
    if(c &amp;&amp; (+a[2]&lt;=c.frame || (a.length&gt;=10 &amp;&amp; c.trial!==null &amp;&amp; +a[8]&lt;=c.trial))) return false;
    first=+a[3]===6 || +a[6]===0 ? 3 : +a[6];
    last=+a[3]===6 || +a[6]===0 ? 7 : first;
    // Older firmware has no candidate anchor: show missing timing, not a false zero.
    start=a.length&gt;=10 ? this.frames[+a[9]] : null;trigger=this.frames[+a[2]];
    c={session:this.session,frame:+a[2],start_frame:a.length&gt;=10 ? +a[9] : null,
      trial:a.length&gt;=10 ? +a[8] : null,number:+a[3],expected:last-first+1,
      received:0,confirmed:0,measured:0,complete:false,nodes:{},
      timing_source:start ? start.timing_source : 'unknown',
      recognized_ms:start ? start.recognized_ms : null,input_sim_ms:start ? start.sim_ms : null,detect_sim_ms:simMs,
      max_camera_to_node_ms:null};
    this.startAnchor=start;this.triggerAnchor=trigger;
    for(i=first;i&lt;=last;i++) c.nodes[i]={node:i,seq:null,received:false,confirmed:false,
      failed:false,send_sim_ms:null,receive_sim_ms:null,receive_wall_ms:null,
      camera_to_node_ms:null,trigger_to_node_ms:null,input_to_node_sim_ms:null,
      network_ms:null,rtt_ms:null,hops:null};
    this.current=c;return true;
  }
  if(!c || c.complete) return false;
  if(a[0]==='BTL' &amp;&amp; a[1]==='SEND' &amp;&amp; emitter===2) {
    n=c.nodes[+a[3]];
    if(!n || (c.trial!==null &amp;&amp; c.trial!==+a[4]) || n.seq!==null) return false;
    c.trial=+a[4];n.seq=+a[2];n.send_sim_ms=simMs;return true;
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='APPLY') {
    n=c.nodes[+a[2]];
    if(!n || emitter!==n.node || n.seq!==+a[3] || c.trial!==+a[4] ||
       n.received || (+a[14]!==0 &amp;&amp; +a[14]!==1)) return false;
    n.received=true;n.receive_sim_ms=simMs;n.receive_wall_ms=wallMs;n.hops=+a[13];
    n.camera_to_node_ms=this.elapsed(this.startAnchor,monoMs);
    n.trigger_to_node_ms=this.elapsed(this.triggerAnchor,monoMs);
    n.input_to_node_sim_ms=this.startAnchor ? this.delta(simMs,this.startAnchor.sim_ms) : null;
    n.network_ms=this.delta(simMs,n.send_sim_ms);c.received++;
    if(n.camera_to_node_ms!==null) {
      c.measured++;
      c.max_camera_to_node_ms=c.max_camera_to_node_ms===null ? n.camera_to_node_ms : Math.max(c.max_camera_to_node_ms,n.camera_to_node_ms);
    }
    return true;
  }
  if(a[0]==='BTL' &amp;&amp; (a[1]==='ACK' || a[1]==='FAIL') &amp;&amp; emitter===2) {
    n=c.nodes[+a[3]];
    if(!n || n.seq!==+a[2] || c.trial!==+a[4]) return false;
    if(a[1]==='ACK') {
      if(n.confirmed) return false;
      n.confirmed=true;n.rtt_ms=this.delta(simMs,n.send_sim_ms);c.confirmed++;
    } else {
      if(n.failed || n.confirmed) return false;
      n.failed=true;n.timeout=true;
    }
    return true;
  }
  if(a[0]==='CAM' &amp;&amp; a[1]==='RESULT' &amp;&amp; emitter===2 &amp;&amp; +a[2]===c.frame &amp;&amp; +a[3]===c.number) {
    c.complete=true;this.justFinished=true;return true;
  }
  return false;
};
CameraLatency.csvHeader='session,trial,frame,start_frame,number,node,seq,timing_source,recognized_ms,send_sim_ms,receive_sim_ms,receive_wall_ms,camera_to_node_ms,trigger_to_node_ms,input_to_node_sim_ms,network_ms,rtt_ms,hops,received,confirmed,outcome';
CameraLatency.format=function(v) {return v===null || v===undefined ? '' : Number(v).toFixed(3);};
CameraLatency.prototype.csvRows=function() {
  var c=this.current,rows=[],i,n,fmt=CameraLatency.format;
  if(!c) return rows;
  for(i=3;i&lt;=7;i++) {
    n=c.nodes[i];if(!n) continue;
    rows.push([c.session,c.trial,c.frame,c.start_frame,c.number,n.node,n.seq,c.timing_source,
      c.recognized_ms,fmt(n.send_sim_ms),fmt(n.receive_sim_ms),n.receive_wall_ms,
      fmt(n.camera_to_node_ms),fmt(n.trigger_to_node_ms),fmt(n.input_to_node_sim_ms),
      fmt(n.network_ms),fmt(n.rtt_ms),n.hops,n.received?1:0,n.confirmed?1:0,
      n.received ? (n.confirmed ? 'received_confirmed' : 'received_no_ack') :
        (n.confirmed ? 'confirmed_no_receive_log' : 'not_received')].join(','));
  }
  return rows;
};

/* Camera preview and UI controls only. Nothing in this mailbox injects a
 * finger frame, changes a gate, or substitutes for an observed network event.
 * ES5 for the Java 8/Nashorn used by classic Cooja.
 */
function CameraViewMailbox(directory,session,warning) {
  this.directory=directory;this.session=String(session);this.warning=warning;
  this.view=null;this.revision=0;this.imageKey=null;this.warned=false;
  this.pendingRevision=null;this.pendingCamera=null;this.pendingUntil=0;
  this.File=Java.type('java.io.File');this.Files=Java.type('java.nio.file.Files');
  this.String=Java.type('java.lang.String');
  this.Standard=Java.type('java.nio.file.StandardCopyOption');
  this.metadataFile=new this.File(directory,'camera_view.json');
  this.imageFile=new this.File(directory,'camera_view.jpg');
  this.controlFile=new this.File(directory,'camera_control.json');
}
CameraViewMailbox.prototype.integer=function(value,min,max) {
  return typeof value==='number' &amp;&amp; isFinite(value) &amp;&amp; Math.floor(value)===value &amp;&amp; value&gt;=min &amp;&amp; value&lt;=max;
};
CameraViewMailbox.prototype.warn=function(reason) {
  if(this.warned) return;this.warned=true;
  try {if(typeof this.warning==='function') this.warning(String(reason));} catch(ignore) {}
};
CameraViewMailbox.prototype.valid=function(value) {
  var integer=this.integer;
  if(!value || typeof value!=='object' || Array.isArray(value) ||
     value.session!==this.session || typeof value.camera_session!=='string' ||
     !/^[A-Za-z0-9_-]{1,96}$/.test(value.camera_session) ||
     !integer(value.timestamp_ms,0,9007199254740991) || !integer(value.frame,0,9007199254740991) ||
     typeof value.alive!=='boolean' || typeof value.enabled!=='boolean') return false;
  if(value.has_image!==undefined &amp;&amp; typeof value.has_image!=='boolean') return false;
  if(value.ui!==undefined &amp;&amp; value.ui!=='cooja' &amp;&amp; value.ui!=='separate') return false;
  if(value.control_revision!==undefined &amp;&amp; !integer(value.control_revision,-1,9007199254740991)) return false;
  var fields={present:[0,1],right:[0,31],left:[0,31],count_a:[0,5],count_b:[0,5],total:[0,10],ai_ms:[0,60000]};
  for(var name in fields) {
    if(Object.prototype.hasOwnProperty.call(fields,name) &amp;&amp; value[name]!==null &amp;&amp; value[name]!==undefined &amp;&amp;
       !integer(value[name],fields[name][0],fields[name][1])) return false;
  }
  if(value.target!==undefined &amp;&amp; value.target!==null &amp;&amp; value.target!==0 &amp;&amp; !integer(value.target,3,7)) return false;
  if(value.step!==undefined &amp;&amp; value.step!==null &amp;&amp; !integer(value.step,1,100)) return false;
  if(value.mode!==undefined &amp;&amp; value.mode!==null &amp;&amp; (typeof value.mode!=='string' || value.mode.length&gt;160)) return false;
  return true;
};
CameraViewMailbox.prototype.sanitize=function(value) {
  var result={session:this.session,camera_session:value.camera_session,timestamp_ms:value.timestamp_ms,
    frame:value.frame,alive:value.alive,enabled:value.enabled,has_image:value.has_image!==false,
    control_revision:value.control_revision===undefined ? -1 : value.control_revision,
    ui:value.ui===undefined ? 'cooja' : value.ui};
  var fields=['present','right','left','count_a','count_b','total','ai_ms','target','step'];
  for(var i=0;i&lt;fields.length;i++) result[fields[i]]=value[fields[i]]===undefined ? null : value[fields[i]];
  result.mode=typeof value.mode==='string' ? value.mode.replace(/[\r\n]/g,' ') : '';
  return result;
};
CameraViewMailbox.prototype.isFresh=function(view,nowMs) {
  if(!view || !view.alive) return false;
  var age=nowMs-view.timestamp_ms;
  return age&gt;=-200 &amp;&amp; age&lt;=2000;
};
CameraViewMailbox.prototype.poll=function(nowMs) {
  var image=null;
  try {
    if(this.metadataFile.isFile() &amp;&amp; this.metadataFile.length()&gt;0 &amp;&amp; this.metadataFile.length()&lt;4096) {
      var raw=JSON.parse(String(new this.String(this.Files.readAllBytes(this.metadataFile.toPath()),'UTF-8')));
      if(this.valid(raw)) {
        var previous=this.view;
        // Regressing observations cannot revive a stopped worker or replace a
        // later camera frame. A new worker has a distinct camera_session.
        if(!previous || raw.camera_session!==previous.camera_session ||
           (raw.frame&gt;=previous.frame &amp;&amp; raw.timestamp_ms&gt;=previous.timestamp_ms)) {
          this.view=this.sanitize(raw);
          this.revision=Math.max(this.revision,this.view.control_revision);
          if(this.pendingCamera!==this.view.camera_session || this.view.control_revision&gt;=this.pendingRevision) {
            this.pendingRevision=null;this.pendingCamera=null;
          }
        }
      }
    }
    var fresh=this.isFresh(this.view,nowMs),key=this.view ? this.view.camera_session+':'+this.view.frame : null;
    if(fresh &amp;&amp; this.view.has_image &amp;&amp; key!==this.imageKey &amp;&amp; this.imageFile.isFile() &amp;&amp;
       this.imageFile.length()&gt;=4 &amp;&amp; this.imageFile.length()&lt;=524288) {
      var bytes=this.Files.readAllBytes(this.imageFile.toPath());
      if(bytes.length&gt;=4 &amp;&amp; bytes.length&lt;=524288 &amp;&amp; (bytes[0]&amp;255)===255 &amp;&amp; (bytes[1]&amp;255)===216 &amp;&amp;
         (bytes[bytes.length-2]&amp;255)===255 &amp;&amp; (bytes[bytes.length-1]&amp;255)===217) {
        image=bytes;this.imageKey=key;
      }
    }
  } catch(ignore) { /* An interrupted write or invalid preview is not input. */ }
  var resultView=this.view ? this.sanitize(this.view) : null;
  var resultFresh=this.isFresh(this.view,nowMs);
  if(resultView) resultView.fresh=resultFresh;
  return {view:resultView,fresh:resultFresh,image:image};
};
CameraViewMailbox.prototype.control=function(action,nowMs) {
  if(typeof action!=='string' || !/^(e|a|z|x|c|v|b|\[|\]|q|1|2|3|4|5)$/.test(action) ||
     !this.isFresh(this.view,nowMs)) return false;
  // The worker may take hundreds of milliseconds between reads. Wait for its
  // acknowledgement instead of overwriting an unread Enable/Pause click.
  if(this.pendingRevision!==null &amp;&amp; this.pendingCamera===this.view.camera_session &amp;&amp; nowMs&lt;=this.pendingUntil) return false;
  // Expiration abandons the previous click. Never replay a toggle automatically.
  this.pendingRevision=null;this.pendingCamera=null;
  var next=this.revision+1;
  var data={session:this.session,camera_session:this.view.camera_session,revision:next,
    timestamp_ms:nowMs,action:action};
  try {
    var temporary=new this.File(this.directory,'camera_control.tmp');
    this.Files.write(temporary.toPath(),new this.String(JSON.stringify(data)).getBytes('UTF-8'));
    this.Files.move(temporary.toPath(),this.controlFile.toPath(),
      Java.to([this.Standard.REPLACE_EXISTING,this.Standard.ATOMIC_MOVE],'java.nio.file.CopyOption[]'));
    this.revision=next;this.pendingRevision=next;this.pendingCamera=this.view.camera_session;
    this.pendingUntil=nowMs+2000;return true;
  } catch(e) {this.warn(e);return false;}
};

/* Pure display model for the Cooja dashboard. ES5 for classic Java 8 Nashorn.
 * Input/output wall clock labels are observations; elapsed comes from the
 * monotonic-anchored collector, never by subtracting simulation from wall time.
 */
function cameraDashboardModel(status) {
  function record(value) {return value &amp;&amp; typeof value==='object' &amp;&amp; !Array.isArray(value);}
  function number(value) {return typeof value==='number' &amp;&amp; isFinite(value) &amp;&amp; value&gt;=0;}
  function integer(value,min,max) {return number(value) &amp;&amp; Math.floor(value)===value &amp;&amp; value&gt;=min &amp;&amp; value&lt;=max;}
  function count(value) {return integer(value,0,9007199254740991) ? value : 0;}
  function ms(value) {return number(value) ? value.toFixed(1) : '--';}
  function pad(value,size) {var text=String(value);while(text.length&lt;size) text='0'+text;return text;}
  function wall(value) {
    if(!number(value)) return '--';
    var date=new Date(value);
    if(!isFinite(date.getTime())) return '--';
    return pad(date.getHours(),2)+':'+pad(date.getMinutes(),2)+':'+pad(date.getSeconds(),2)+'.'+pad(date.getMilliseconds(),3);
  }
  function bits(mask) {
    if(!integer(mask,0,31)) return null;
    var total=0;while(mask) {total+=mask&amp;1;mask&gt;&gt;=1;}return total;
  }
  function sample(value) {
    if(!record(value)) return '-- + -- = --';
    var a=integer(value.count_a,0,5) ? value.count_a : bits(value.right);
    var b=integer(value.count_b,0,5) ? value.count_b : bits(value.left);
    return a===null || b===null ? '-- + -- = --' : a+' + '+b+' = '+(a+b);
  }
  status=record(status) ? status : {};
  var delivered=record(status.camera) ? status.camera : null;
  var view=record(status.camera_view) &amp;&amp; status.camera_view.session===status.session ? status.camera_view : null;
  var camera=view || delivered;
  var edge=record(status.edge_input) ? status.edge_input : null;
  var timing=record(status.latency) ? status.latency : null;
  if(timing &amp;&amp; timing.session!==undefined &amp;&amp; timing.session!==status.session) timing=null;
  var stats=record(status.stats) ? status.stats : {};
  var commands=count(stats.commands),acks=count(stats.acks),failed=count(stats.failed);
  var completed=count(stats.completed_commands),completedAcks=count(stats.completed_acks);
  var states={warming:'WARMING UP',ready:'READY',busy:'BUSY',error:'ERROR'};
  var source=timing ? timing.timing_source : null;
  var label=source==='recognition' ? 'Recognition' : source==='publish' ? 'Publish' : 'Input';
  var viewFresh=!!(view &amp;&amp; view.alive &amp;&amp; status.camera_view_fresh===true);
  var live=view ? viewFresh : status.input_fresh===true &amp;&amp; camera!==null;
  var sourceMode=view ? (!view.alive ? 'CAMERA CLOSED' : !viewFresh ? 'STALE CAMERA' : view.enabled ? 'LIVE' : 'PREVIEW - E TO SEND') :
    (live ? 'LIVE' : camera ? 'STALE INPUT' : 'WAITING CAMERA');
  var model={
    title:'BTL  |  IPv6 / CoAP / 6LoWPAN',
    state:states[status.state] || 'WARMING UP',
    state_tone:status.state==='error' ? 'bad' : status.state==='ready' ? 'good' : 'warn',
    camera:'Camera: '+sample(camera)+(camera &amp;&amp; !live ? ' (stale)' : ''),
    edge:'Edge ID 2 '+(edge ? 'input: '+sample(edge) : delivered ? 'delivered: '+sample(delivered) : 'input: -- + -- = --'),
    last:'LAST: waiting for gesture',
    source:sourceMode+' | AI '+ms(camera &amp;&amp; camera.ai_ms)+' ms',
    camera_session:view ? view.camera_session : null,
    camera_available:viewFresh,
    camera_enabled:!!(view &amp;&amp; view.enabled),
    camera_mode:view ? String(view.mode || '') : 'Start camera to show recognition here',
    camera_target:view ? 'Target: '+(view.target===0 ? 'ALL 5' : 'LIGHT '+(view.target-2))+' | Step: '+view.step : 'Target: -- | Step: --',
    root:'Root ID 1: RPL',
    summary:'Session: '+commands+' commands | '+acks+' ACK | '+failed+' failed | '+count(stats.completed_gestures)+' completed gestures',
    rate:'ACK rate (completed): '+(completed&gt;0 &amp;&amp; completedAcks&lt;=completed ? (100*completedAcks/completed).toFixed(1)+'%' : '--'),
    total:'Per-light latency: waiting for gesture',
    clock_note:'Each Cam -&gt; Light time starts at the same camera recognition | Net/RTT: simulation ms',
    input_source:label,
    cards:[]
  };
  var names={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'};
  if(timing) {
    model.last=(timing.complete ? 'LAST ' : 'ACTIVE ')+'G'+timing.number+' '+(names[timing.number] || '--')+
      ' | RX '+count(timing.received)+'/'+count(timing.expected)+' | ACK '+count(timing.confirmed)+'/'+count(timing.expected);
  }
  for(var id=3;id&lt;=7;id++) {
    var lamp=record(status.lamps) &amp;&amp; record(status.lamps[id]) ? status.lamps[id] : {};
    var node=timing &amp;&amp; record(timing.nodes) &amp;&amp; record(timing.nodes[id]) ? timing.nodes[id] : null;
    var on=lamp.on===1 || lamp.on===true ? true : lamp.on===0 || lamp.on===false ? false : null;
    var level=number(lamp.brightness) &amp;&amp; lamp.brightness&lt;=100 ? lamp.brightness : null;
    var modes={0:'RED',1:'GREEN',2:'BLINK'};
    var ack='WAITING',tone='muted';
    if(timing &amp;&amp; !node) ack='NOT TARGETED';
    else if(node) {
      if(node.confirmed &amp;&amp; node.received) {ack='ACK';tone='good';}
      else if(node.confirmed) {ack='ACK; RX log missing';tone='warn';}
      else if(node.received) {ack=timing.complete || node.failed || node.timeout ? 'RECEIVED / NO ACK' : 'RECEIVED; WAIT ACK';tone='warn';}
      else if(timing.complete || node.failed || node.timeout) {ack='TIMEOUT / NO RX';tone='bad';}
      else {ack=node.seq===null || node.seq===undefined ? 'QUEUED' : 'PENDING';tone='warn';}
    }
    var received=node &amp;&amp; node.received;
    model.cards.push({
      node:id,title:'LIGHT '+(id-2)+' | ID '+id,on:on,on_text:on===null ? '--' : on ? 'ON' : 'OFF',
      level:level,level_text:'Level: '+(level===null ? '--' : String(level))+'%',
      mode:'Mode: '+(integer(lamp.mode,0,2) ? modes[lamp.mode] : '--'),
      ack:ack,ack_tone:tone,
      input:'IN  '+(node ? wall(timing.recognized_ms) : '--'),
      output:'OUT '+(received ? wall(node.receive_wall_ms) : '--'),
      elapsed:'Cam -&gt; Light '+(id-2)+': '+(received ? ms(node.camera_to_node_ms) : '--')+' ms',
      input_sim:'In sim: '+(node ? ms(timing.input_sim_ms) : '--')+' ms',
      output_sim:'Out sim: '+(received ? ms(node.receive_sim_ms) : '--')+' ms',
      network:'Net '+(received ? ms(node.network_ms) : '--')+' | RTT '+(node &amp;&amp; node.confirmed ? ms(node.rtt_ms) : '--')+' ms sim',
      hop:'Hop '+(received &amp;&amp; integer(node.hops,1,255) ? node.hops : '--')
    });
  }
  if(timing) {
    var measured=0,observedNodes=record(timing.nodes) ? timing.nodes : {};
    for(var target in observedNodes) {
      if(!Object.prototype.hasOwnProperty.call(observedNodes,target)) continue;
      var result=observedNodes[target];
      if(record(result) &amp;&amp; result.received &amp;&amp; number(result.camera_to_node_ms)) {
        measured++;
      }
    }
    var expected=count(timing.expected),receivedCount=count(timing.received);
    model.total='Per-light measured '+measured+'/'+expected+' | RX '+receivedCount+'/'+expected;
  }
  return model;
}

/* Report layout: a large camera above the five-light timing board.
 * Java 8/Nashorn; all Swing changes happen on the EDT. Preview and status
 * snapshots cross threads through Java atomics. Radio/gate code is untouched.
 */
function CameraDashboard(simulation,warning,sendControl) {
  this.simulation=simulation;this.warning=warning;this.sendControl=sendControl;
  this.disabled=false;this.warned=false;this.frame=null;this.ui=null;this.observer=null;this.cooja=null;
  this.pending=null;this.previewPending=null;this.waitingPreview=null;
  this.queued=null;this.closed=null;this.Swing=null;this.Runnable=null;
  try {
    var Cooja=Java.type('org.contikios.cooja.Cooja');
    if(!Cooja.isVisualized()){this.disabled=true;return;}
    this.cooja=simulation.getCooja();
    var Reference=Java.type('java.util.concurrent.atomic.AtomicReference');
    var BooleanType=Java.type('java.util.concurrent.atomic.AtomicBoolean');
    this.pending=new Reference();this.previewPending=new Reference();
    this.queued=new BooleanType(false);this.closed=new BooleanType(false);
    this.Swing=Java.type('javax.swing.SwingUtilities');this.Runnable=Java.type('java.lang.Runnable');
  } catch(e){this.disabled=true;this.warn(e);}
}
CameraDashboard.prototype.warn=function(reason){
  if(this.warned)return;this.warned=true;
  try{if(typeof this.warning==='function')this.warning(String(reason));}catch(ignore){}
};
CameraDashboard.prototype.update=function(status){
  if(this.disabled||this.closed.get())return;
  try{
    this.pending.set(new java.lang.String(JSON.stringify({model:cameraDashboardModel(status),
      view:status.camera_view||null,fresh:status.camera_view_fresh===true,report_dir:status.report_dir||null})));
    this.schedule();
  }catch(e){this.warn(e);}
};
CameraDashboard.prototype.updatePreview=function(bytes,cameraSession,frame){
  if(this.disabled||this.closed.get()||!bytes)return;
  this.previewPending.set(Java.to([bytes,new java.lang.String(String(cameraSession)),java.lang.Long.valueOf(Number(frame))],'java.lang.Object[]'));
  this.schedule();
};
CameraDashboard.prototype.schedule=function(){
  if(this.closed.get()||!this.queued.compareAndSet(false,true))return;
  var self=this;
  this.Swing.invokeLater(new this.Runnable({run:function(){
    try{
      if(self.closed.get())return;
      var snapshot=self.pending.getAndSet(null),preview=self.previewPending.getAndSet(null);
      if(snapshot!==null||preview!==null){
        if(!self.frame)self.create();
        if(self.frame&amp;&amp;!self.closed.get()){
          if(snapshot!==null){var data=JSON.parse(String(snapshot));self.render(data.model,data.view,data.fresh,data.report_dir);}
          if(preview!==null)self.waitingPreview=preview;
          if(self.waitingPreview!==null&amp;&amp;self.renderPreview(self.waitingPreview))self.waitingPreview=null;
        }
      }
    }catch(e){self.warn(e);self.dispose();}
    finally{
      self.queued.set(false);
      if(!self.closed.get()&amp;&amp;(self.pending.get()!==null||self.previewPending.get()!==null))self.schedule();
    }
  }}));
};
CameraDashboard.prototype.create=function(){
  if(this.cooja.getSimulation()!==this.simulation){this.dispose();return;}
  var Frame=Java.type('javax.swing.JFrame'),Panel=Java.type('javax.swing.JPanel'),Label=Java.type('javax.swing.JLabel');
  var Progress=Java.type('javax.swing.JProgressBar');
  var Scroll=Java.type('javax.swing.JScrollPane'),Split=Java.type('javax.swing.JSplitPane');
  var Box=Java.type('javax.swing.BoxLayout'),Scrollable=Java.type('javax.swing.Scrollable');
  var Borders=Java.type('javax.swing.BorderFactory'),Border=Java.type('java.awt.BorderLayout'),Grid=Java.type('java.awt.GridLayout');
  var Dimension=Java.type('java.awt.Dimension'),Font=Java.type('java.awt.Font'),Color=Java.type('java.awt.Color');
  var Graphics=Java.type('java.awt.GraphicsEnvironment'),Toolkit=Java.type('java.awt.Toolkit'),Hints=Java.type('java.awt.RenderingHints');
  var Windows=Java.type('java.awt.Window'),Adapter=Java.type('java.awt.event.WindowAdapter'),Observer=Java.type('java.util.Observer');
  var Component=Java.type('javax.swing.JComponent'),Key=Java.type('javax.swing.KeyStroke');
  var Action=Java.extend(Java.type('javax.swing.AbstractAction')),System=Java.type('java.lang.System');
  var self=this,name='BTL_CAMERA_DASHBOARD',existing=Windows.getWindows();
  for(var old=0;old&lt;existing.length;old++)if(String(existing[old].getName())===name)existing[old].dispose();
  var colors={bg:new Color(36,29,26),card:new Color(59,48,42),text:new Color(239,234,230),
    muted:new Color(172,162,154),good:new Color(130,219,102),warn:new Color(245,194,94),bad:new Color(244,119,111)};
  function panel(l,bg){var p=new Panel(l);p.setBackground(bg||colors.bg);return p;}
  function label(size,bold,tone){var l=new Label(' ');l.setForeground(colors[tone||'text']);l.setFont(new Font('Dialog',bold?Font.BOLD:Font.PLAIN,size));return l;}
  function row(left,right){var p=panel(new Border(8,0));p.add(left,Border.CENTER);if(right)p.add(right,Border.EAST);return p;}
  function line(p,size,bold,tone,height){var l=label(size,bold,tone);l.setAlignmentX(0);l.setMaximumSize(new Dimension(2147483647,height));p.add(l);return l;}
  var ui={colors:colors,Font:Font,cards:[],previewImage:null,previewFrame:-1,cameraSession:null,
    fresh:false,controlEnabled:false,drawBounds:null,reportDir:null,saving:false,saveNotice:''};this.ui=ui;
  var Preview=Java.extend(Panel,{
    paintComponent:function(g){
      var w=ui.preview.getWidth(),h=ui.preview.getHeight();g.setColor(new Color(10,10,10));g.fillRect(0,0,w,h);ui.drawBounds=null;
      var image=ui.previewImage;
      if(image){
        var scale=Math.min(w/image.getWidth(),h/image.getHeight());
        var dw=Math.max(1,Math.round(image.getWidth()*scale)),dh=Math.max(1,Math.round(image.getHeight()*scale));
        var x=Math.floor((w-dw)/2),y=Math.floor((h-dh)/2);
        g.setRenderingHint(Hints.KEY_INTERPOLATION,Hints.VALUE_INTERPOLATION_BILINEAR);g.drawImage(image,x,y,dw,dh,null);
        ui.drawBounds={x:x,y:y,width:dw,height:dh};
        if(!ui.fresh){g.setColor(new Color(0,0,0,155));g.fillRect(0,0,w,h);}
      }
      if(!image||!ui.fresh){g.setColor(colors.warn);g.setFont(new Font('Dialog',Font.BOLD,17));g.drawString(image?'CAMERA STOPPED / STALE IMAGE':'WAITING FOR CAMERA',20,32);}
    }
  });
  ui.preview=new Preview();ui.preview.setPreferredSize(new Dimension(960,540));ui.preview.setMinimumSize(new Dimension(100,120));
  var cameraArea=panel(new Border(0,4));cameraArea.setBorder(Borders.createEmptyBorder(5,8,0,8));cameraArea.add(ui.preview,Border.CENTER);
  ui.cameraInfo=label(11,false,'muted');cameraArea.add(ui.cameraInfo,Border.NORTH);
  ui.preview.setToolTipText('E: send/pause | A: all | 1-5: light | [ ]: step | Ctrl+S: save PNG | F11: maximize | Q/Esc: stop');
  var scroll=null,Board=Java.extend(Panel,Scrollable);
  var board=new Board(new Border(0,5),{
    getPreferredScrollableViewportSize:function(){return new Dimension(1040,335);},
    getScrollableTracksViewportWidth:function(){return scroll!==null&amp;&amp;scroll.getViewport().getWidth()&gt;=760;},
    getScrollableTracksViewportHeight:function(){return scroll!==null&amp;&amp;scroll.getViewport().getHeight()&gt;=335;},
    getScrollableUnitIncrement:function(){return 16;},getScrollableBlockIncrement:function(){return 64;}
  });board.setBackground(colors.bg);board.setBorder(Borders.createEmptyBorder(5,8,5,8));
  var header=panel(new Grid(4,1,0,1));header.setPreferredSize(new Dimension(1000,75));
  ui.title=label(18,true);ui.state=label(16,true,'good');header.add(row(ui.title,ui.state));
  ui.camera=label(15,true,'good');ui.source=label(11,false,'muted');header.add(row(ui.camera,ui.source));
  ui.edge=label(11,false,'muted');ui.root=label(11,false,'muted');header.add(row(ui.edge,ui.root));
  ui.last=label(13,true,'good');ui.total=label(12,true,'good');header.add(row(ui.last,ui.total));board.add(header,Border.NORTH);
  var cards=panel(new Grid(1,5,7,0));
  for(var i=0;i&lt;5;i++){
    var p=panel(null,colors.card);p.setLayout(new Box(p,Box.Y_AXIS));
    p.setBorder(Borders.createCompoundBorder(Borders.createMatteBorder(3,0,0,0,colors.good),Borders.createEmptyBorder(4,6,4,6)));
    var c={panel:p};c.title=line(p,11,false,'text',17);c.on=line(p,21,true,'muted',25);c.level=line(p,11,false,'text',17);
    c.bar=new Progress(0,100);c.bar.setForeground(colors.good);c.bar.setBackground(new Color(89,77,69));c.bar.setBorderPainted(false);c.bar.setStringPainted(false);c.bar.setAlignmentX(0);c.bar.setMaximumSize(new Dimension(2147483647,4));p.add(c.bar);
    c.mode=line(p,11,false,'muted',17);c.ack=line(p,14,true,'good',19);c.network=line(p,10,false,'muted',17);
    c.input=line(p,11,false,'text',18);c.output=line(p,11,false,'text',18);c.elapsed=line(p,14,true,'good',23);
    c.input_sim=line(p,10,false,'muted',16);c.output_sim=line(p,10,false,'muted',16);ui.cards.push(c);cards.add(p);
  }
  board.add(cards,Border.CENTER);
  var footer=panel(new Grid(2,1,0,1));ui.summary=label(11,false);ui.rate=label(10,false,'muted');ui.clock_note=label(10,false,'muted');
  footer.add(row(ui.summary,ui.rate));footer.add(ui.clock_note);board.add(footer,Border.SOUTH);
  board.setPreferredSize(new Dimension(1040,335));
  scroll=new Scroll(board);scroll.setBorder(Borders.createEmptyBorder());scroll.getViewport().setBackground(colors.bg);scroll.setMinimumSize(new Dimension(200,100));
  // The board may scroll when the user gives more room to the camera. All
  // measurements remain accessible; the divider does not change any timing.
  ui.board=board;ui.boardScroll=scroll;
  var split=new Split(Split.VERTICAL_SPLIT,cameraArea,scroll);ui.split=split;
  split.setResizeWeight(.56);split.setContinuousLayout(true);split.setOneTouchExpandable(true);split.setDividerSize(8);
  split.setBorder(Borders.createEmptyBorder());
  var root=panel(new Border());root.add(split,Border.CENTER);ui.content=root;
  var frame=new Frame('BTL | Camera + 5 lights | Input / Output timing');this.frame=frame;
  frame.setName(name);frame.setDefaultCloseOperation(Frame.DISPOSE_ON_CLOSE);frame.setContentPane(root);frame.setMinimumSize(new Dimension(780,500));
  var config=Graphics.getLocalGraphicsEnvironment().getDefaultScreenDevice().getDefaultConfiguration();
  var bounds=config.getBounds(),insets=Toolkit.getDefaultToolkit().getScreenInsets(config);
  frame.setBounds(bounds.x+insets.left+6,bounds.y+insets.top+6,
    Math.max(780,bounds.width-insets.left-insets.right-12),Math.max(500,bounds.height-insets.top-insets.bottom-12));
  split.setDividerLocation(.56);
  var Listener=Java.extend(Adapter);frame.addWindowListener(new Listener({windowClosed:function(){self.dispose();}}));
  this.observer=new Observer({update:function(){if(self.cooja.getSimulation()!==self.simulation)self.close();}});this.cooja.addObserver(this.observer);
  var keys=['e','a','z','x','c','v','b','1','2','3','4','5','[',']','q'];
  for(i=0;i&lt;keys.length;i++)(function(key){
    var id='camera-'+key;frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('typed '+key),id);
    frame.getRootPane().getActionMap().put(id,new Action({actionPerformed:function(){self.control(key);}}));
  })(keys[i]);
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('F11'),'maximize');
  frame.getRootPane().getActionMap().put('maximize',new Action({actionPerformed:function(){self.maximize();}}));
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('ESCAPE'),'camera-q');
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('control S'),'save-report');
  frame.getRootPane().getActionMap().put('save-report',new Action({actionPerformed:function(){self.saveReport();}}));
  if(String(System.getProperty('btl.dashboard.test_hidden','false'))==='true')frame.addNotify();else frame.setVisible(true);
  var selfSplit=split;
  this.Swing.invokeLater(new this.Runnable({run:function(){if(!self.closed.get())selfSplit.setDividerLocation(.56);}}));
};
CameraDashboard.prototype.control=function(action){
  if(!this.ui||!this.ui.controlEnabled||typeof this.sendControl!=='function')return;
  try{this.sendControl(action,this.ui.cameraSession);}catch(e){this.warn(e);}
};
CameraDashboard.prototype.maximize=function(){
  if(!this.frame)return;var Frame=Java.type('javax.swing.JFrame');
  this.frame.setExtendedState((this.frame.getExtendedState()&amp;Frame.MAXIMIZED_BOTH)!==0?Frame.NORMAL:Frame.MAXIMIZED_BOTH);
};
CameraDashboard.prototype.render=function(model,view,fresh,reportDir){
  var ui=this.ui;ui.reportDir=reportDir?String(reportDir):null;
  var fields=['title','state','camera','edge','root','last','total','summary','rate','clock_note'];
  for(var k=0;k&lt;fields.length;k++){ui[fields[k]].setText(String(model[fields[k]]||' '));ui[fields[k]].setToolTipText(String(model[fields[k]]||''));}
  ui.source.setText(String(model.source||''));ui.state.setForeground(ui.colors[model.state_tone]||ui.colors.muted);
  ui.cameraInfoText=String(model.camera_target||'Target: -- | Step: --')+' | '+String(model.camera_mode||'');
  var cameraInfo=ui.cameraInfoText+(ui.saveNotice?' | '+ui.saveNotice:'');
  ui.cameraInfo.setText(cameraInfo);ui.cameraInfo.setToolTipText(cameraInfo);
  var session=view?String(view.camera_session):null;
  if(ui.cameraSession!==session){ui.cameraSession=session;ui.previewFrame=-1;ui.previewImage=null;ui.preview.repaint();}
  ui.fresh=!!(fresh&amp;&amp;view&amp;&amp;view.alive!==false);ui.controlEnabled=ui.fresh&amp;&amp;view.ui!=='separate';
  if(view&amp;&amp;view.has_image===false){ui.previewImage=null;ui.preview.repaint();}
  for(var i=0;i&lt;ui.cards.length;i++){
    var c=ui.cards[i],data=model.cards[i];c.title.setText(data.title);c.on.setText('\u25cf '+data.on_text);c.on.setForeground(data.on===true?ui.colors.good:ui.colors.muted);
    c.level.setText(data.level_text);c.bar.setValue(data.level===null?0:data.level);c.bar.setVisible(data.level!==null);
    c.mode.setText(data.mode+' | '+data.hop);c.ack.setText(data.ack);c.ack.setFont(new ui.Font('Dialog',ui.Font.BOLD,data.ack.length&gt;12?10:14));c.ack.setForeground(ui.colors[data.ack_tone]||ui.colors.muted);
    c.network.setText(data.network);c.input.setText(data.input);c.output.setText(data.output);c.elapsed.setText(data.elapsed);
    c.input_sim.setText(data.input_sim);c.output_sim.setText(data.output_sim);c.elapsed.setToolTipText(data.elapsed);c.ack.setToolTipText(data.ack);c.network.setToolTipText(data.network);
  }
  ui.preview.repaint();
};
CameraDashboard.prototype.renderPreview=function(preview){
  var ui=this.ui;if(!ui)return false;
  if(String(preview[1])!==ui.cameraSession)return false;
  if(Number(preview[2])&lt;=ui.previewFrame)return true;
  var Stream=Java.type('java.io.ByteArrayInputStream'),ImageIO=Java.type('javax.imageio.ImageIO');
  var stream=new Stream(preview[0]);
  try{
    var image=ImageIO.read(stream);
    if(image&amp;&amp;image.getWidth()&lt;=1920&amp;&amp;image.getHeight()&lt;=1440){ui.previewImage=image;ui.previewFrame=Number(preview[2]);ui.preview.repaint();}
    else{ui.previewImage=null;ui.preview.repaint();}
  }catch(e){ui.previewImage=null;ui.preview.repaint();this.warn('Camera preview unavailable: '+e);}
  finally{stream.close();}
  return true;
};
CameraDashboard.prototype.captureReportImage=function(){
  // Render a full report independently of the VM display resolution. Resize
  // only the content pane during this EDT call, then restore every view setting.
  // The native frame never moves/resizes, so the user sees no desktop flicker.
  var ui=this.ui,content=this.frame.getContentPane(),Image=Java.type('java.awt.image.BufferedImage');
  var oldSize=content.getSize(),oldDivider=ui.split.getDividerLocation();
  var oldPosition=ui.boardScroll.getViewport().getViewPosition();
  function layout(component){
    if(typeof component.doLayout==='function')component.doLayout();
    if(typeof component.getComponents==='function'){
      var children=component.getComponents();for(var i=0;i&lt;children.length;i++)layout(children[i]);
    }
  }
  var width=Math.max(1280,oldSize.width),height=Math.max(960,oldSize.height),image;
  try{
    content.setSize(width,height);layout(content);ui.split.setDividerLocation(.57);layout(content);
    ui.boardScroll.getViewport().setViewPosition(new java.awt.Point(0,0));
    image=new Image(width,height,Image.TYPE_INT_RGB);
    var graphics=image.createGraphics();content.printAll(graphics);graphics.dispose();
  }finally{
    content.setSize(oldSize);layout(content);ui.split.setDividerLocation(oldDivider);layout(content);
    ui.boardScroll.getViewport().setViewPosition(oldPosition);content.repaint();
  }
  return image;
};
CameraDashboard.prototype.saveReport=function(){
  var self=this,ui=this.ui;if(!ui||!ui.reportDir||ui.saving)return;
  var Image=Java.type('java.awt.image.BufferedImage'),File=Java.type('java.io.File'),ImageIO=Java.type('javax.imageio.ImageIO');
  var Thread=Java.type('java.lang.Thread'),System=Java.type('java.lang.System');
  var image=this.captureReportImage();
  var file=new File(new File(ui.reportDir),'report-'+String(System.currentTimeMillis())+'.png');
  ui.saving=true;ui.saveNotice='Saving PNG...';ui.cameraInfo.setText(ui.cameraInfoText+' | '+ui.saveNotice);
  var writer=new Thread(new this.Runnable({run:function(){
    var error=null;
    try{file.getParentFile().mkdirs();if(!ImageIO.write(image,'png',file))throw new Error('PNG writer unavailable');}
    catch(e){error=String(e);}
    self.Swing.invokeLater(new self.Runnable({run:function(){
      ui.saving=false;if(self.closed.get())return;
      ui.saveNotice=error?'Save failed':'Saved PNG: '+String(file.getName());
      ui.cameraInfo.setText(ui.cameraInfoText+' | '+ui.saveNotice);
      ui.cameraInfo.setToolTipText(error||String(file.getAbsolutePath()));
      if(error)self.warn(error);else self.lastReportPath=String(file.getAbsolutePath());
    }}));
  }}));writer.setName('BTL-report-png');writer.start();
};
CameraDashboard.prototype.dispose=function(){
  if(this.closed)this.closed.set(true);if(this.pending)this.pending.set(null);if(this.previewPending)this.previewPending.set(null);this.waitingPreview=null;
  if(this.observer&amp;&amp;this.cooja){this.cooja.deleteObserver(this.observer);this.observer=null;}
  if(this.frame&amp;&amp;this.frame.isDisplayable())this.frame.dispose();
};
CameraDashboard.prototype.close=function(){
  if(this.disabled||!this.closed)return;this.closed.set(true);this.pending.set(null);this.previewPending.set(null);
  var self=this;this.Swing.invokeLater(new this.Runnable({run:function(){self.dispose();}}));
};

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
  for(var i=0;i&lt;rows.length;i++) log.log('LATENCY,'+rows[i]+'\n');
}
function writeStatus() {
  status.timestamp_ms=Number(System.currentTimeMillis());
  var tmp=new File(dir,'status.tmp');
  Files.write(tmp.toPath(),new java.lang.String(JSON.stringify(status)).getBytes('UTF-8'));
  Files.move(tmp.toPath(),statusFile.toPath(),Java.to([Standard.REPLACE_EXISTING,Standard.ATOMIC_MOVE],'java.nio.file.CopyOption[]'));
  dashboard.update(status);
}
function integer(v,min,max) {return typeof v==='number' &amp;&amp; isFinite(v) &amp;&amp; Math.floor(v)===v &amp;&amp; v&gt;=min &amp;&amp; v&lt;=max;}
function bitCount(mask) {var n=0;while(mask) {n+=mask&amp;1;mask&gt;&gt;=1;}return n;}
function pollCamera(simMs) {
  var now=Number(System.currentTimeMillis());
  // Camera images and controls belong to the report UI. Only frame.json feeds
  // Edge and the existing gate/timing path.
  var preview=cameraView.poll(now);
  status.camera_view=preview.view;status.camera_view_fresh=preview.fresh===true;
  controlCamera.set(preview.fresh &amp;&amp; preview.view ? new java.lang.String(preview.view.camera_session) : null);
  if(preview.image!==null &amp;&amp; preview.view) dashboard.updatePreview(preview.image,preview.view.camera_session,preview.view.frame);
  var control=controls.peek();
  if(control!==null) {
    var pieces=String(control).split(',');
    if(!preview.fresh || !preview.view || pieces[0]!==preview.view.camera_session) controls.poll();
    else if(cameraView.control(pieces[1],now)) controls.poll();
  }
  try {
    if(ready &amp;&amp; frameFile.isFile() &amp;&amp; frameFile.length()&lt;2048) {
      var f=JSON.parse(String(new java.lang.String(Files.readAllBytes(frameFile.toPath()),'UTF-8')));
      var valid=f.session===status.session &amp;&amp; integer(f.frame,0,2147483647) &amp;&amp;
        integer(f.timestamp_ms,0,9007199254740991) &amp;&amp; now-f.timestamp_ms&gt;=-200 &amp;&amp; now-f.timestamp_ms&lt;=500 &amp;&amp;
        (f.recognized_ms===undefined || (integer(f.recognized_ms,0,9007199254740991) &amp;&amp;
          now-f.recognized_ms&gt;=-200 &amp;&amp; now-f.recognized_ms&lt;=500)) &amp;&amp;
        integer(f.present,0,1) &amp;&amp; integer(f.right,0,31) &amp;&amp; integer(f.left,0,31) &amp;&amp;
        (f.target===0 || integer(f.target,3,7)) &amp;&amp; integer(f.step,1,100) &amp;&amp;
        (f.present===1 || (f.right===0 &amp;&amp; f.left===0));
      if(valid &amp;&amp; f.frame&gt;lastFrame) {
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
  status.input_fresh=lastFresh&gt;0 &amp;&amp; now-lastFresh&lt;=500;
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
  if(start&lt;0) start=line.indexOf('CAM,');
  if(start&lt;0) continue;
  line=line.substring(start);
  log.log('EVT,'+eventSimMs.toFixed(3)+','+id+','+line+'\n');
  var a=line.split(',');
  var timingChanged=latency.consume(line,Number(id),eventSimMs,eventWallMs,eventMonoMs);
  if(timingChanged) {
    status.latency=latency.current;
    if(latency.justFinished) appendLatency();
  }
  if(line==='CAM,READY' &amp;&amp; Number(id)===2 &amp;&amp; !ready) {
    edge=mote;serial=edge.getInterfaces().getLog();ready=true;status.state='ready';
    sim.setSpeedLimit(java.lang.Double.valueOf(1.0));
    writeStatus();
  }
  if(a[0]==='CAM' &amp;&amp; a[1]==='DETECT' &amp;&amp; timingChanged) {
    status.state='busy';status.number=+a[3];status.result=null;
  }
  if(a[0]==='CAM' &amp;&amp; a[1]==='INPUT' &amp;&amp; Number(id)===2 &amp;&amp; a.length===8 &amp;&amp;
     integer(+a[2],0,2147483647) &amp;&amp; integer(+a[3],0,1) &amp;&amp; integer(+a[4],0,31) &amp;&amp; integer(+a[5],0,31) &amp;&amp;
     latency.frames[+a[2]] &amp;&amp; (!status.edge_input || +a[2]&gt;status.edge_input.frame)) {
    status.edge_input={frame:+a[2],present:+a[3],right:+a[4],left:+a[5],
      count_a:bitCount(+a[4]),count_b:bitCount(+a[5]),total:bitCount(+a[4])+bitCount(+a[5]),
      received_sim_ms:eventSimMs};
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='STATE' &amp;&amp; a.length===6 &amp;&amp; Number(id)===+a[2] &amp;&amp; Number(id)&gt;=3 &amp;&amp; Number(id)&lt;=7 &amp;&amp;
     integer(+a[3],0,1) &amp;&amp; integer(+a[4],0,100) &amp;&amp; integer(+a[5],0,2)) {
    status.lamps[a[2]]={on:+a[3],brightness:+a[4],mode:+a[5]};
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='APPLY' &amp;&amp; timingChanged) {
    status.lamps[a[2]]={on:+a[10],brightness:+a[11],mode:+a[12]};
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='ACK' &amp;&amp; timingChanged) {
    status.lamps[a[3]]={on:+a[5],brightness:+a[6],mode:+a[7]};
    status.stats.acks++;
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='SEND' &amp;&amp; timingChanged) status.stats.commands++;
  if(a[0]==='BTL' &amp;&amp; a[1]==='FAIL' &amp;&amp; timingChanged) status.stats.failed++;
  if(latency.justFinished) {
    status.state='ready';status.result={frame:+a[2],number:+a[3],confirmed:+a[4],expected:+a[5]};
    status.stats.completed_gestures++;
    status.stats.completed_commands+=latency.current.expected;
    status.stats.completed_acks+=latency.current.confirmed;
  }
  if(a[0]==='BTL' &amp;&amp; a[1]==='FATAL') {status.state='error';status.error=line;writeStatus();log.testFailed();}
  writeStatus();
  if(latency.justFinished &amp;&amp; System.getProperty('btl.camera.test_results')!==null) {
    var expectedResults=+String(System.getProperty('btl.camera.test_results'));
    status.test_results=(status.test_results||0)+1;writeStatus();
    if(status.test_results&gt;=expectedResults) {log.log('CAMERA_INPUT_TEST_COMPLETE\n');log.testOK();}
  }
}</script>
      <active>true</active>
    </plugin_config>
    <width>489</width>
    <z>3</z>
    <height>264</height>
    <location_x>1341</location_x>
    <location_y>463</location_y>
  </plugin>
</simconf>

