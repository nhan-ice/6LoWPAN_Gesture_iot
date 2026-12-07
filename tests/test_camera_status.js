/* ES5 fixture for the exact live status reducer used inside Cooja. */
var fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');
var src=fs.readFileSync(path.join(__dirname,'../tools/camera_local.js'),'utf8');
var ctx={};vm.createContext(ctx);vm.runInContext(src.slice(src.indexOf('function newStatus'),src.indexOf('// END PURE STATUS REDUCER')),ctx);
var s=ctx.newStatus('test');
function feed(line,t){ctx.reduceStatus(s,line,t);}
for(var n=3;n<=7;n++)feed('BTL,LAMP_STATE,'+n+',0,50,0',0);
feed('CAM,READY',120000);assert(s.state==='ready');
feed('CAM,DETECT,11,6,7,7,5,20',121000);assert(s.active.a===3&&s.active.b===3);
for(var n=3;n<=7;n++)assert(s.lamps[n].delivery==='QUEUED');
for(var n=3;n<=7;n++){
  feed('BTL,SEND,'+n+','+n+',1,6,0',122000+n*100);
  feed('BTL,APPLY,'+n+','+n+',1,6,0,0,50,0,1,50,0,'+(n-1)+',0',122010+n*100);
  assert(s.lamps[n].on===0 && s.lamps[n].delivery==='APPLIED');
  feed('BTL,ACK,'+n+','+n+',1,1,50,0,0',122040+n*100);
  assert(s.lamps[n].on===1 && s.lamps[n].delivery==='ACK' && s.lamps[n].hops===n-1 && s.lamps[n].latency_ms===40);
  feed('BTL,ACK,'+n+','+n+',1,1,50,0,0',122041+n*100); // duplicate must not inflate metrics
}
feed('CAM,RESULT,11,6,5,5',123000);
assert(s.result.a===3&&s.result.b===3&&s.result.number===6&&s.result.confirmed===5);
assert(s.metrics.commands===5&&s.metrics.acks===5&&s.metrics.gestures===1);
feed('CAM,DETECT,12,2,3,0,3,20',124000);
feed('BTL,SEND,8,3,2,1,0',124100);
feed('BTL,APPLY,3,8,2,1,0,1,50,0,0,50,0,2,0',124110);
feed('BTL,FAIL,8,3,2',125000);
feed('CAM,RESULT,12,2,0,1',125250);
assert(s.lamps[3].on===1 && s.lamps[3].reported.on===0 && s.lamps[3].delivery==='NO ACK');
assert(s.metrics.commands===6&&s.metrics.acks===5&&s.metrics.failures===1);
assert(s.last_result.confirmed===0&&s.last_result.expected===1);
console.log('CAMERA_STATUS_PASS: all 5 ACK states, real hops/RTT, duplicate and failed ACK distinction');
