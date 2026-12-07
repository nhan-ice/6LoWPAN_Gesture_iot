#include "command-protocol.h"
#include "gesture.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int decode(const char *s,command_t *c) {
  return command_decode((const uint8_t *)s,strlen(s),c);
}
int main(void) {
  char text[COMMAND_TEXT_CAP],reply[ACK_TEXT_CAP];
  command_t c,d;
  command_ack_t a,b;
  light_model_t lamps[5],before;
  sample_t samples[SAMPLE_COUNT];features_t f;
  unsigned i,trial,target,first,last,requests=0;
  uint16_t seq=0;
  int n;
  const char *bad[]={"", "seq=0&cmd=ON", "seq=65536&cmd=ON",
    "seq=-1&cmd=ON", "seq=1x&cmd=ON", "seq=1&cmd=BOGUS",
    "seq=1&cmd=ON&arg=20", "seq=1&cmd=BRIGHT_UP&arg=101",
    "seq=1&seq=2&cmd=ON", "seq=1&cmd=ON&cmd=OFF",
    "seq=1&cmd=ON&", "seq=1&&cmd=ON", "seq=1&cmd=ON&x=0",
    "seq=1&cmd=ON\n", "seq=1&cmd=ON=OFF", "cmd=ON", "seq=1"};
  for(i=0;i<sizeof(bad)/sizeof(bad[0]);i++) assert(!decode(bad[i],&c));
  assert(!command_decode(NULL,0,&c));
  assert(!command_decode((const uint8_t *)"seq=1\0&cmd=ON",13,&c));
  assert(decode("seq=1&cmd=BRIGHT_UP",&c) && c.arg==20 && c.trial==0);
  assert(decode("cmd=OFF&trial=6&seq=65535",&c) && c.arg==0 && c.seq==65535);
  c.seq=65535;c.trial=65535;c.op=OP_DOWN;c.arg=100;
  n=command_encode(text,sizeof(text),&c);assert(n>0 && n<COMMAND_TEXT_CAP);
  assert(command_decode((const uint8_t *)text,n,&d));
  assert(d.seq==c.seq && d.trial==c.trial && d.op==c.op && d.arg==c.arg);
  assert(command_encode(text,5,&c)<0);
  assert(!command_ack_decode((const uint8_t *)"ACK,OK",6,&a));
  a.seq=65535;a.node=7;a.op=OP_DOWN;a.status=APPLY_DUPLICATE;
  a.state.on=1;a.state.brightness=100;a.state.mode=2;
  n=command_ack_encode(reply,sizeof(reply),&a);assert(n>0 && n<ACK_TEXT_CAP);
  assert(command_ack_decode((const uint8_t *)reply,n,&b));
  assert(command_ack_matches(&b,&c,7));
  assert(!command_ack_matches(&b,&c,6));
  b.seq--;assert(!command_ack_matches(&b,&c,7));b=a;b.op=OP_ON;
  assert(!command_ack_matches(&b,&c,7));
  assert(!command_ack_decode((const uint8_t *)reply,n-1,&b));
  for(i=0;i<5;i++) light_init(&lamps[i]);
  /* Actual classifier -> text codec -> lamp -> ACK for 30 gestures, 5 targets. */
  for(trial=0;trial<30;trial++) {
    uint8_t truth=(uint8_t)(1+trial%6),pred;
    gesture_generate(truth,(uint16_t)trial,2026,10,samples);
    pred=gesture_classify(samples,50000,&f);assert(pred==truth);
    c.op=light_op_for_number(pred);c.arg=pred==3 || pred==4 ? 20 : 0;
    c.trial=(uint16_t)trial;
    first=pred==6 ? 3 : 3+(trial/6)%5;last=pred==6 ? 7 : first;
    for(target=first;target<=last;target++) {
      light_model_t *m=&lamps[target-3];uint8_t saved;
      c.seq=++seq;n=command_encode(text,sizeof(text),&c);assert(n>0);
      assert(command_decode((const uint8_t *)text,n,&d));
      assert(command_apply(m,&d)==APPLY_OK);before=*m;
      assert(command_apply(m,&d)==APPLY_DUPLICATE);
      assert(!memcmp(&before,m,sizeof(before)));
      saved=d.op;d.op=d.op==OP_OFF ? OP_ON : OP_OFF;d.arg=0;
      assert(command_apply(m,&d)==APPLY_INVALID);
      assert(!memcmp(&before,m,sizeof(before)));
      d=c;assert(d.op==saved);
      if(d.seq>1) {d.seq--;assert(command_apply(m,&d)==APPLY_STALE);}
      a.seq=c.seq;a.node=(uint8_t)target;a.op=c.op;
      a.state=m->state;a.status=APPLY_OK;
      n=command_ack_encode(reply,sizeof(reply),&a);assert(n>0);
      assert(command_ack_decode((const uint8_t *)reply,n,&b));
      assert(command_ack_matches(&b,&c,(uint8_t)target));requests++;
    }
  }
  assert(requests==50);
  /* Bounded random input, useful with ASan/UBSan. */
  {
    uint32_t rng=12345;uint8_t raw[96];unsigned j;
    for(i=0;i<20000;i++) {
      for(j=0;j<sizeof(raw);j++) {rng=rng*1664525UL+1013904223UL;raw[j]=(uint8_t)(rng>>24);}
      command_decode(raw,i%sizeof(raw),&d);
      command_ack_decode(raw,i%sizeof(raw),&b);
    }
  }
  puts("PROTOCOL_PASS: parser, malformed packets, ACK correlation, duplicate/stale, 30 gestures / 50 commands");
  return 0;
}
