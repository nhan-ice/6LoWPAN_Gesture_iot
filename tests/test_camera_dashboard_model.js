/* Dashboard display facts: no camera, Swing or Cooja required. */
var assert=require('assert'),fs=require('fs'),path=require('path'),vm=require('vm');
var context={};vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname,'../tools/camera_dashboard_model.js'),'utf8'),context);
var display=context.cameraDashboardModel;
var empty=display(null);
assert.strictEqual(empty.cards.length,5);
assert.strictEqual(empty.state,'WARMING UP');
assert.strictEqual(empty.rate,'ACK rate (completed): --');
assert.strictEqual(empty.cards[0].on_text,'--');
assert.strictEqual(empty.cards[0].elapsed,'Cam -> Light 1: -- ms');
assert.strictEqual(empty.cards[0].input,'IN  --');

var input=new Date(2026,11,4,9,37,43,123).getTime();
var status={session:'current',state:'ready',input_fresh:true,
  camera:{frame:42,right:7,left:0,ai_ms:465},
  edge_input:{frame:42,count_a:3,count_b:0},
  stats:{commands:15,acks:14,failed:1,completed_gestures:3,completed_commands:15,completed_acks:14},
  lamps:{'3':{on:0,brightness:70,mode:0},'4':{on:1,brightness:0,mode:1},'5':{on:1,brightness:90,mode:2}},
  latency:{session:'current',number:3,expected:2,received:2,confirmed:1,complete:true,
    recognized_ms:input,input_sim_ms:120000,timing_source:'recognition',nodes:{
      '3':{seq:11,received:true,confirmed:true,receive_wall_ms:input+650,
        receive_sim_ms:120625,camera_to_node_ms:650,network_ms:20,rtt_ms:35,hops:2},
      '4':{seq:12,received:true,confirmed:false,failed:true,receive_wall_ms:input+1250,
        receive_sim_ms:121225,camera_to_node_ms:1250,network_ms:25,rtt_ms:null,hops:3}}}};
var original=JSON.stringify(status),model=display(status);
assert.strictEqual(JSON.stringify(status),original,'model must not mutate collector or lamp state');
assert.strictEqual(model.camera,'Camera: 3 + 0 = 3');
assert.strictEqual(model.edge,'Edge ID 2 input: 3 + 0 = 3');
assert.strictEqual(model.source,'LIVE | AI 465.0 ms');
assert.strictEqual(model.last,'LAST G3 BRIGHT + | RX 2/2 | ACK 1/2');
assert.strictEqual(model.rate,'ACK rate (completed): 93.3%');
assert.strictEqual(model.summary,'Session: 15 commands | 14 ACK | 1 failed | 3 completed gestures');
assert.strictEqual(model.total,'Per-light measured 2/2 | RX 2/2');
var card=model.cards[0];
assert.strictEqual(card.input,'IN  09:37:43.123');
assert.strictEqual(card.output,'OUT 09:37:43.773');
assert.strictEqual(card.elapsed,'Cam -> Light 1: 650.0 ms');
assert.strictEqual(card.input_sim,'In sim: 120000.0 ms');
assert.strictEqual(card.output_sim,'Out sim: 120625.0 ms');
assert.strictEqual(card.network,'Net 20.0 | RTT 35.0 ms sim');
assert.strictEqual(card.hop,'Hop 2');assert.strictEqual(card.on,false);
assert.strictEqual(card.on_text,'OFF');assert.strictEqual(card.level,70);
assert.strictEqual(card.mode,'Mode: RED');assert.strictEqual(card.ack,'ACK');
assert.strictEqual(model.cards[1].level,0,'zero brightness is a valid observation');
assert.strictEqual(model.cards[1].mode,'Mode: GREEN');
assert.strictEqual(model.cards[1].ack,'RECEIVED / NO ACK');
assert.strictEqual(model.cards[1].elapsed,'Cam -> Light 2: 1250.0 ms');
assert.strictEqual(model.cards[1].network,'Net 25.0 | RTT -- ms sim');
assert.strictEqual(model.cards[2].mode,'Mode: BLINK');
assert.strictEqual(model.cards[2].ack,'NOT TARGETED');
assert.strictEqual(model.cards[2].input,'IN  --');
assert.strictEqual(model.cards[2].output,'OUT --');
assert.strictEqual(model.cards[2].elapsed,'Cam -> Light 3: -- ms');

status.input_fresh=false;
model=display(status);
assert.strictEqual(model.camera,'Camera: 3 + 0 = 3 (stale)');
assert.strictEqual(model.source,'STALE INPUT | AI 465.0 ms');
delete status.edge_input;
assert.strictEqual(display(status).edge,'Edge ID 2 delivered: 3 + 0 = 3');
status.latency.timing_source='publish';assert.strictEqual(display(status).input_source,'Publish');

// Completion rate excludes currently pending commands from the denominator.
status.stats.commands=20;status.stats.acks=19;
assert.strictEqual(display(status).rate,'ACK rate (completed): 93.3%');
status.stats.completed_commands=0;status.stats.completed_acks=0;
assert.strictEqual(display(status).rate,'ACK rate (completed): --');

// ACK alone does not fabricate a receipt timestamp or elapsed time.
status.latency.nodes['3']={seq:11,received:false,confirmed:true,rtt_ms:45};
status.latency.received=1;
model=display(status);assert.strictEqual(model.cards[0].ack,'ACK; RX log missing');
assert.strictEqual(model.total,'Per-light measured 1/2 | RX 1/2');
assert.strictEqual(model.cards[0].output,'OUT --');
assert.strictEqual(model.cards[0].elapsed,'Cam -> Light 1: -- ms');
assert.strictEqual(model.cards[0].network,'Net -- | RTT 45.0 ms sim');

status.latency.complete=false;
status.latency.nodes['3']={seq:null,received:false,confirmed:false};
assert.strictEqual(display(status).cards[0].ack,'QUEUED');
status.latency.nodes['3'].seq=11;assert.strictEqual(display(status).cards[0].ack,'PENDING');
status.latency.nodes['3'].failed=true;assert.strictEqual(display(status).cards[0].ack,'TIMEOUT / NO RX');

// Time is not rounded down to seconds and missing data is never silently zero.
status.latency.nodes['3']={seq:11,received:true,confirmed:false,camera_to_node_ms:125678.9,
  receive_wall_ms:input+125678.9,network_ms:0,hops:1};
model=display(status);assert.strictEqual(model.cards[0].elapsed,'Cam -> Light 1: 125678.9 ms');
assert.strictEqual(model.cards[0].network,'Net 0.0 | RTT -- ms sim');
assert.strictEqual(model.cards[0].output_sim,'Out sim: -- ms');
for(var i=0;i<5;i++) {
  status.latency.nodes['3'].camera_to_node_ms=[null,undefined,NaN,-1,'650'][i];
  assert.strictEqual(display(status).cards[0].elapsed,'Cam -> Light 1: -- ms');
}
status.latency.session='previous';
model=display(status);assert.strictEqual(model.cards[0].ack,'WAITING');
assert.strictEqual(model.cards[0].input,'IN  --');assert.strictEqual(model.last,'LAST: waiting for gesture');
// Preview is visible even when sending is paused; it never masquerades as an
// Edge input or replaces the measured command's time anchor.
var preview={session:'preview',state:'ready',camera_view_fresh:true,
  camera_view:{session:'preview',camera_session:'worker-1',alive:true,enabled:false,
    count_a:3,count_b:2,ai_ms:120,target:0,step:20,mode:'PREVIEW'}};
model=display(preview);
assert.strictEqual(model.camera,'Camera: 3 + 2 = 5');
assert.strictEqual(model.edge,'Edge ID 2 input: -- + -- = --');
assert.strictEqual(model.camera_available,true);
assert.strictEqual(model.camera_enabled,false);
assert.strictEqual(model.source,'PREVIEW - E TO SEND | AI 120.0 ms');
assert.strictEqual(model.cards[0].input,'IN  --');
preview.camera_view_fresh=false;
assert(display(preview).source.indexOf('STALE CAMERA')===0);
preview.camera_view.alive=false;
assert(display(preview).source.indexOf('CAMERA CLOSED')===0);
preview.camera_view.session='old';
assert.strictEqual(display(preview).camera_session,null);
console.log('CAMERA_DASHBOARD_MODEL_PASS: five lamps, input/output timing, clocks, preview without injection, stale input, missing data, lost ACK and completed rate');
