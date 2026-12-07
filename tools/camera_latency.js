/* ES5: shared by Cooja/Nashorn and the host regression tests.
 * Wall durations use a host monotonic clock after mailbox ingestion; simulation
 * durations use Cooja's global event time. Never subtract the two clock domains.
 */
function CameraLatency(session) {
  this.session=session;
  this.frames={};this.frameOrder=[];this.current=null;this.justFinished=false;
}
CameraLatency.prototype.recordFrame=function(f,simMs,wallMs,monoMs) {
  if(this.frames[f.frame]) return;
  var recognition=typeof f.recognized_ms==='number' && isFinite(f.recognized_ms);
  var stamp=recognition ? f.recognized_ms : f.timestamp_ms;
  this.frames[f.frame]={sim_ms:simMs,mono_ms:monoMs,recognized_ms:stamp,
    age_ms:wallMs-stamp,timing_source:recognition && f.timing_source==='recognition' ? 'recognition' : 'publish'};
  this.frameOrder.push(f.frame);
  if(this.frameOrder.length>1024) delete this.frames[this.frameOrder.shift()];
};
CameraLatency.prototype.elapsed=function(anchor,monoMs) {
  if(!anchor || anchor.age_ms<0 || monoMs<anchor.mono_ms) return null;
  return anchor.age_ms+monoMs-anchor.mono_ms;
};
CameraLatency.prototype.delta=function(end,start) {
  return typeof start==='number' && end>=start ? end-start : null;
};
CameraLatency.prototype.consume=function(line,emitter,simMs,wallMs,monoMs) {
  this.justFinished=false;
  var a=line.split(','),c=this.current,n,first,last,i,start,trigger;
  if(a[0]==='CAM' && a[1]==='DETECT' && emitter===2) {
    if(c && (+a[2]<=c.frame || (a.length>=10 && c.trial!==null && +a[8]<=c.trial))) return false;
    first=+a[3]===6 || +a[6]===0 ? 3 : +a[6];
    last=+a[3]===6 || +a[6]===0 ? 7 : first;
    // Older firmware has no candidate anchor: show missing timing, not a false zero.
    start=a.length>=10 ? this.frames[+a[9]] : null;trigger=this.frames[+a[2]];
    c={session:this.session,frame:+a[2],start_frame:a.length>=10 ? +a[9] : null,
      trial:a.length>=10 ? +a[8] : null,number:+a[3],expected:last-first+1,
      received:0,confirmed:0,measured:0,complete:false,nodes:{},
      timing_source:start ? start.timing_source : 'unknown',
      recognized_ms:start ? start.recognized_ms : null,input_sim_ms:start ? start.sim_ms : null,detect_sim_ms:simMs,
      max_camera_to_node_ms:null};
    this.startAnchor=start;this.triggerAnchor=trigger;
    for(i=first;i<=last;i++) c.nodes[i]={node:i,seq:null,received:false,confirmed:false,
      failed:false,send_sim_ms:null,receive_sim_ms:null,receive_wall_ms:null,
      camera_to_node_ms:null,trigger_to_node_ms:null,input_to_node_sim_ms:null,
      network_ms:null,rtt_ms:null,hops:null};
    this.current=c;return true;
  }
  if(!c || c.complete) return false;
  if(a[0]==='BTL' && a[1]==='SEND' && emitter===2) {
    n=c.nodes[+a[3]];
    if(!n || (c.trial!==null && c.trial!==+a[4]) || n.seq!==null) return false;
    c.trial=+a[4];n.seq=+a[2];n.send_sim_ms=simMs;return true;
  }
  if(a[0]==='BTL' && a[1]==='APPLY') {
    n=c.nodes[+a[2]];
    if(!n || emitter!==n.node || n.seq!==+a[3] || c.trial!==+a[4] ||
       n.received || (+a[14]!==0 && +a[14]!==1)) return false;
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
  if(a[0]==='BTL' && (a[1]==='ACK' || a[1]==='FAIL') && emitter===2) {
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
  if(a[0]==='CAM' && a[1]==='RESULT' && emitter===2 && +a[2]===c.frame && +a[3]===c.number) {
    c.complete=true;this.justFinished=true;return true;
  }
  return false;
};
CameraLatency.csvHeader='session,trial,frame,start_frame,number,node,seq,timing_source,recognized_ms,send_sim_ms,receive_sim_ms,receive_wall_ms,camera_to_node_ms,trigger_to_node_ms,input_to_node_sim_ms,network_ms,rtt_ms,hops,received,confirmed,outcome';
CameraLatency.format=function(v) {return v===null || v===undefined ? '' : Number(v).toFixed(3);};
CameraLatency.prototype.csvRows=function() {
  var c=this.current,rows=[],i,n,fmt=CameraLatency.format;
  if(!c) return rows;
  for(i=3;i<=7;i++) {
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
