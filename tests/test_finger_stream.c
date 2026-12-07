#include "finger-stream.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static void test_candidate_frame(void) {
  finger_gate_t g;
  finger_frame_t f;
  unsigned t;
  finger_gate_init(&g);memset(&f,0,sizeof(f));
  f.present=1;f.right=7;f.left=7;f.step=20;f.target=3;f.frame=100;
  assert(!finger_gate_update(&g,&f,0,1));
  assert(g.candidate==6 && g.candidate_frame==100);
  /* Same total six keeps its start, including different selected targets. */
  for(t=50;t<FINGER_STABLE_MS;t+=50) {
    ++f.frame;f.right=15;f.left=3;f.target=7;
    assert(!finger_gate_update(&g,&f,t,1));
    assert(g.candidate_frame==100);
  }
  ++f.frame;f.right=31;f.left=1;
  assert(finger_gate_update(&g,&f,FINGER_STABLE_MS,1)==6);
  assert(g.candidate_frame==100 && f.frame!=g.candidate_frame);
  /* An outage restarts stability, without authorizing a repeated command. */
  f.frame=200;assert(!finger_gate_update(&g,&f,1600,1));
  assert(g.candidate_frame==200 && g.since==1600);
  for(t=1650;t<=2250;t+=50) {
    ++f.frame;assert(!finger_gate_update(&g,&f,t,1));
    assert(g.candidate_frame==200);
  }
  /* Busy frames cannot become the beginning of the next command. */
  f.frame=300;f.right=7;f.left=0;
  assert(!finger_gate_update(&g,&f,2300,0));
  assert(g.candidate==0 && g.candidate_frame==0);
  f.frame=301;assert(!finger_gate_update(&g,&f,2350,1));
  assert(g.candidate_frame==301);
  f.frame=302;f.target=3;assert(!finger_gate_update(&g,&f,2400,1));
  assert(g.candidate_frame==302 && g.since==2400);
  f.frame=303;f.step=25;assert(!finger_gate_update(&g,&f,2450,1));
  assert(g.candidate_frame==303 && g.since==2450);
  /* A mask change with the same total/target/step keeps this anchor. */
  f.frame=304;f.right=11;assert(!finger_gate_update(&g,&f,2500,1));
  assert(g.candidate_frame==303);
  /* Unsupported signs and release erase the prior candidate metadata. */
  f.frame=305;f.right=31;f.left=31;
  assert(!finger_gate_update(&g,&f,2550,1));
  assert(g.candidate==0 && g.candidate_frame==0);
  f.frame=306;f.right=1;f.left=0;
  assert(!finger_gate_update(&g,&f,2600,1));assert(g.candidate_frame==306);
  f.frame=307;f.present=0;f.right=0;
  assert(!finger_gate_update(&g,&f,2650,1));
  assert(g.candidate==0 && g.candidate_frame==0);
  /* Zero is a valid input frame ID, distinguished by candidate != 0. */
  finger_gate_init(&g);f.frame=0;f.present=1;f.right=1;
  assert(!finger_gate_update(&g,&f,0,1));
  assert(g.candidate==1 && g.candidate_frame==0);
}
int main(void) {
  finger_gate_t g;finger_frame_t f;
  unsigned mask,t,bits,n;
  const char *bad[]={"", "F,1,1,32,0,0,20", "F,1,0,1,0,0,20",
    "F,1,1,1,0,2,20", "F,1,1,1,0,0,0", "F,1,1,1,0,0,101",
    "F,-1,1,1,0,0,20", "F,2147483648,1,1,0,0,20", "F,1,1,1,0,0,20x",
    "F,1,1,1,0,0,20,1", "F,1,1,1,0,0"};
  for(t=0;t<sizeof(bad)/sizeof(bad[0]);t++)assert(!finger_frame_parse(bad[t],&f));
  assert(finger_frame_parse("F,2147483647,1,31,1,0,20",&f));
  assert(f.frame==2147483647UL && finger_total(f.right,f.left)==6);
  for(mask=0;mask<1024;mask++) {
    finger_gate_init(&g);memset(&f,0,sizeof(f));f.present=1;
    f.right=mask&31;f.left=mask>>5;f.step=20;
    n=0;for(bits=mask;bits;bits>>=1)n+=bits&1;
    assert(finger_total(f.right,f.left)==n);
    for(t=0;t<FINGER_STABLE_MS;t+=50)assert(finger_gate_update(&g,&f,t,1)==0);
    assert(finger_gate_update(&g,&f,FINGER_STABLE_MS,1)==(n>=1 && n<=6 ? n : 0));
    for(t=FINGER_STABLE_MS+50;t<=3000;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  }
  finger_gate_init(&g);f.present=1;f.right=14;f.left=14;f.target=0;f.step=20;
  for(t=0;t<FINGER_STABLE_MS;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.right=30;f.left=6;assert(finger_gate_update(&g,&f,FINGER_STABLE_MS,1)==6);
  f.right=31;f.left=1;assert(!finger_gate_update(&g,&f,FINGER_STABLE_MS+50,1));
  f.right=1;f.left=31;assert(!finger_gate_update(&g,&f,FINGER_STABLE_MS+100,1));
  /* A long input outage must not count as a deliberate hand release. */
  assert(!finger_gate_update(&g,&f,5000,1));
  for(t=5050;t<=5700;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.present=0;f.right=f.left=0;
  for(t=5750;t<=6150;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.present=1;f.right=17; /* thumb+pinky is TWO, never SIX */
  for(t=6200;t<6200+FINGER_STABLE_MS;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  assert(finger_gate_update(&g,&f,6200+FINGER_STABLE_MS,1)==2);
  /* A new total while busy cannot be queued for later execution. */
  f.right=7;
  for(t=6850;t<7850;t+=50)assert(!finger_gate_update(&g,&f,t,0));
  for(t=7850;t<7850+FINGER_STABLE_MS;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  assert(finger_gate_update(&g,&f,7850+FINGER_STABLE_MS,1)==3);
  test_candidate_frame();
  puts("FINGER_STREAM_PASS: 1024 masks, 250 ms stable gate, 3+3/4+2/5+1, no repeats, busy/stale input and candidate frame timing");
  return 0;
}
