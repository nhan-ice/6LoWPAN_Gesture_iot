/* Runs inside the Contiki 3.0 Cooja Simulation Script Editor.
 * time is GLOBAL simulation time in MICROSECONDS. No wall-clock Date.now().
 */
TIMEOUT(7200000, log.log("INCOMPLETE,timeout_before_DONE\n"); log.testFailed());
var trials={}, commands={}, cm=[], ackTimes=[], applyTimes=[], e2eTimes=[];
var cfg=[], stateErrors=0, done=false, rawLines=0;
for(var i=0;i<7;i++){cm[i]=[];for(var j=0;j<7;j++)cm[i][j]=0;}
function stats(a){
  if(!a.length)return "NA,NA,NA";
  a.sort(function(x,y){return x-y;});var sum=0;
  for(var k=0;k<a.length;k++)sum+=a[k];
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
    if(c.state && (c.state[0]!=+a[5] || c.state[1]!=+a[6] || c.state[2]!=+a[7])){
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
    if(c.apply!==undefined && !c.invalid){np++;applyTimes.push(c.apply-c.send);}
    if(c.ack!==undefined && !c.invalid){na++;ackTimes.push(c.ack-c.send);targetStats[c.target].a++;}
    if(c.apply!==undefined && c.ack===undefined)late++;
    if(c.hops!==undefined){hops[c.hops]=(hops[c.hops]||0)+1;targetStats[c.target].h.push(c.hops);}
  }
  for(key in trials){
    g=trials[key];count++;if(g.truth==g.pred)correct++;
    var complete=g.ok==1 && g.end!==undefined;
    for(var ck in commands)if(commands[ck].trial==key && commands[ck].invalid)complete=false;
    if(complete && g.truth==g.pred){endOK++;if(g.lastAck!==undefined)e2eTimes.push(g.lastAck-g.begin);}
    if(g.truth==6){groups++;if(complete && g.pred==6)groupOK++;}
  }
  log.log("SUMMARY,complete,"+done+",trials,"+count+",mock,"+cfg[4]+"\n");
  log.log("SUMMARY,recognition_accuracy_pct,"+(+cfg[4] ? "NA_MOCK" : rate(correct,count))+"\n");
  log.log("SUMMARY,commands,"+ns+",confirmed,"+na+",applied,"+np+",applied_without_ack,"+late+"\n");
  log.log("SUMMARY,confirmed_success_pct,"+rate(na,ns)+",applied_pct,"+rate(np,ns)+"\n");
  log.log("SUMMARY,correct_gesture_all_confirmed_pct,"+(+cfg[4] ? "NA_MOCK" : rate(endOK,count))+"\n");
  log.log("SUMMARY,group_success_pct,"+rate(groupOK,groups)+",state_errors,"+stateErrors+"\n");
  log.log("METRIC,mean_ms,p95_ms,max_ms\nRTT,"+stats(ackTimes)+"\nAPPLY_DELAY,"+stats(applyTimes)+"\nE2E_SUCCESS,"+stats(e2eTimes)+"\n");
  log.log("CONFUSION,true,pred0,pred1,pred2,pred3,pred4,pred5,pred6\n");
  for(var k=1;k<=6;k++)log.log("CM,"+k+","+cm[k].join(",")+"\n");
  for(key in hops)log.log("HOPS,"+key+","+hops[key]+"\n");
  for(key in targetStats){var v=targetStats[key];log.log("TARGET,"+key+","+v.n+","+v.a+","+rate(v.a,v.n)+",hops="+v.h.join("/")+"\n");}
  // testOK means complete collection and valid state transitions, NOT 100% delivery.
  if(done && count==+cfg[1] && stateErrors==0)log.testOK();else log.testFailed();
}
while(true){
  YIELD();
  var text=String(msg), start=text.indexOf("BTL,");
  if(start>=0){
    var line=text.substring(start).replace(/[\r\n]+$/,"");
    var milliseconds=Number(time)/1000;
    log.log("EVT,"+milliseconds.toFixed(3)+","+id+","+line+"\n");
    consume(line,milliseconds);rawLines++;
    if(done)finish();
  }
}
