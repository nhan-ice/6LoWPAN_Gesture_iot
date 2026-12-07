/* Pure display model for the Cooja dashboard. ES5 for classic Java 8 Nashorn.
 * Input/output wall clock labels are observations; elapsed comes from the
 * monotonic-anchored collector, never by subtracting simulation from wall time.
 */
function cameraDashboardModel(status) {
  function record(value) {return value && typeof value==='object' && !Array.isArray(value);}
  function number(value) {return typeof value==='number' && isFinite(value) && value>=0;}
  function integer(value,min,max) {return number(value) && Math.floor(value)===value && value>=min && value<=max;}
  function count(value) {return integer(value,0,9007199254740991) ? value : 0;}
  function ms(value) {return number(value) ? value.toFixed(1) : '--';}
  function pad(value,size) {var text=String(value);while(text.length<size) text='0'+text;return text;}
  function wall(value) {
    if(!number(value)) return '--';
    var date=new Date(value);
    if(!isFinite(date.getTime())) return '--';
    return pad(date.getHours(),2)+':'+pad(date.getMinutes(),2)+':'+pad(date.getSeconds(),2)+'.'+pad(date.getMilliseconds(),3);
  }
  function bits(mask) {
    if(!integer(mask,0,31)) return null;
    var total=0;while(mask) {total+=mask&1;mask>>=1;}return total;
  }
  function sample(value) {
    if(!record(value)) return '-- + -- = --';
    var a=integer(value.count_a,0,5) ? value.count_a : bits(value.right);
    var b=integer(value.count_b,0,5) ? value.count_b : bits(value.left);
    return a===null || b===null ? '-- + -- = --' : a+' + '+b+' = '+(a+b);
  }
  status=record(status) ? status : {};
  var delivered=record(status.camera) ? status.camera : null;
  var view=record(status.camera_view) && status.camera_view.session===status.session ? status.camera_view : null;
  var camera=view || delivered;
  var edge=record(status.edge_input) ? status.edge_input : null;
  var timing=record(status.latency) ? status.latency : null;
  if(timing && timing.session!==undefined && timing.session!==status.session) timing=null;
  var stats=record(status.stats) ? status.stats : {};
  var commands=count(stats.commands),acks=count(stats.acks),failed=count(stats.failed);
  var completed=count(stats.completed_commands),completedAcks=count(stats.completed_acks);
  var states={warming:'WARMING UP',ready:'READY',busy:'BUSY',error:'ERROR'};
  var source=timing ? timing.timing_source : null;
  var label=source==='recognition' ? 'Recognition' : source==='publish' ? 'Publish' : 'Input';
  var viewFresh=!!(view && view.alive && status.camera_view_fresh===true);
  var live=view ? viewFresh : status.input_fresh===true && camera!==null;
  var sourceMode=view ? (!view.alive ? 'CAMERA CLOSED' : !viewFresh ? 'STALE CAMERA' : view.enabled ? 'LIVE' : 'PREVIEW - E TO SEND') :
    (live ? 'LIVE' : camera ? 'STALE INPUT' : 'WAITING CAMERA');
  var model={
    title:'BTL  |  IPv6 / CoAP / 6LoWPAN',
    state:states[status.state] || 'WARMING UP',
    state_tone:status.state==='error' ? 'bad' : status.state==='ready' ? 'good' : 'warn',
    camera:'Camera: '+sample(camera)+(camera && !live ? ' (stale)' : ''),
    edge:'Edge ID 2 '+(edge ? 'input: '+sample(edge) : delivered ? 'delivered: '+sample(delivered) : 'input: -- + -- = --'),
    last:'LAST: waiting for gesture',
    source:sourceMode+' | AI '+ms(camera && camera.ai_ms)+' ms',
    camera_session:view ? view.camera_session : null,
    camera_available:viewFresh,
    camera_enabled:!!(view && view.enabled),
    camera_mode:view ? String(view.mode || '') : 'Start camera to show recognition here',
    camera_target:view ? 'Target: '+(view.target===0 ? 'ALL 5' : 'LIGHT '+(view.target-2))+' | Step: '+view.step : 'Target: -- | Step: --',
    root:'Root ID 1: RPL',
    summary:'Session: '+commands+' commands | '+acks+' ACK | '+failed+' failed | '+count(stats.completed_gestures)+' completed gestures',
    rate:'ACK rate (completed): '+(completed>0 && completedAcks<=completed ? (100*completedAcks/completed).toFixed(1)+'%' : '--'),
    total:'Per-light latency: waiting for gesture',
    clock_note:'Each Cam -> Light time starts at the same camera recognition | Net/RTT: simulation ms',
    input_source:label,
    cards:[]
  };
  var names={1:'ON',2:'OFF',3:'BRIGHT +',4:'BRIGHT -',5:'MODE',6:'GROUP TOGGLE'};
  if(timing) {
    model.last=(timing.complete ? 'LAST ' : 'ACTIVE ')+'G'+timing.number+' '+(names[timing.number] || '--')+
      ' | RX '+count(timing.received)+'/'+count(timing.expected)+' | ACK '+count(timing.confirmed)+'/'+count(timing.expected);
  }
  for(var id=3;id<=7;id++) {
    var lamp=record(status.lamps) && record(status.lamps[id]) ? status.lamps[id] : {};
    var node=timing && record(timing.nodes) && record(timing.nodes[id]) ? timing.nodes[id] : null;
    var on=lamp.on===1 || lamp.on===true ? true : lamp.on===0 || lamp.on===false ? false : null;
    var level=number(lamp.brightness) && lamp.brightness<=100 ? lamp.brightness : null;
    var modes={0:'RED',1:'GREEN',2:'BLINK'};
    var ack='WAITING',tone='muted';
    if(timing && !node) ack='NOT TARGETED';
    else if(node) {
      if(node.confirmed && node.received) {ack='ACK';tone='good';}
      else if(node.confirmed) {ack='ACK; RX log missing';tone='warn';}
      else if(node.received) {ack=timing.complete || node.failed || node.timeout ? 'RECEIVED / NO ACK' : 'RECEIVED; WAIT ACK';tone='warn';}
      else if(timing.complete || node.failed || node.timeout) {ack='TIMEOUT / NO RX';tone='bad';}
      else {ack=node.seq===null || node.seq===undefined ? 'QUEUED' : 'PENDING';tone='warn';}
    }
    var received=node && node.received;
    model.cards.push({
      node:id,title:'LIGHT '+(id-2)+' | ID '+id,on:on,on_text:on===null ? '--' : on ? 'ON' : 'OFF',
      level:level,level_text:'Level: '+(level===null ? '--' : String(level))+'%',
      mode:'Mode: '+(integer(lamp.mode,0,2) ? modes[lamp.mode] : '--'),
      ack:ack,ack_tone:tone,
      input:'IN  '+(node ? wall(timing.recognized_ms) : '--'),
      output:'OUT '+(received ? wall(node.receive_wall_ms) : '--'),
      elapsed:'Cam -> Light '+(id-2)+': '+(received ? ms(node.camera_to_node_ms) : '--')+' ms',
      input_sim:'In sim: '+(node ? ms(timing.input_sim_ms) : '--')+' ms',
      output_sim:'Out sim: '+(received ? ms(node.receive_sim_ms) : '--')+' ms',
      network:'Net '+(received ? ms(node.network_ms) : '--')+' | RTT '+(node && node.confirmed ? ms(node.rtt_ms) : '--')+' ms sim',
      hop:'Hop '+(received && integer(node.hops,1,255) ? node.hops : '--')
    });
  }
  if(timing) {
    var measured=0,observedNodes=record(timing.nodes) ? timing.nodes : {};
    for(var target in observedNodes) {
      if(!Object.prototype.hasOwnProperty.call(observedNodes,target)) continue;
      var result=observedNodes[target];
      if(record(result) && result.received && number(result.camera_to_node_ms)) {
        measured++;
      }
    }
    var expected=count(timing.expected),receivedCount=count(timing.received);
    model.total='Per-light measured '+measured+'/'+expected+' | RX '+receivedCount+'/'+expected;
  }
  return model;
}
