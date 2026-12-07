#include "finger-stream.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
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
    for(t=0;t<600;t+=50)assert(finger_gate_update(&g,&f,t,1)==0);
    assert(finger_gate_update(&g,&f,600,1)==(n>=1 && n<=6 ? n : 0));
    for(t=650;t<=3000;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  }
  finger_gate_init(&g);f.present=1;f.right=14;f.left=14;f.target=0;f.step=20;
  for(t=0;t<600;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.right=30;f.left=6;assert(finger_gate_update(&g,&f,600,1)==6);
  f.right=31;f.left=1;assert(!finger_gate_update(&g,&f,650,1));
  f.right=1;f.left=31;assert(!finger_gate_update(&g,&f,700,1));
  /* A long input outage must not count as a deliberate hand release. */
  assert(!finger_gate_update(&g,&f,5000,1));
  for(t=5050;t<=5700;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.present=0;f.right=f.left=0;
  for(t=5750;t<=6150;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  f.present=1;f.right=17; /* thumb+pinky is TWO, never SIX */
  for(t=6200;t<6800;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  assert(finger_gate_update(&g,&f,6800,1)==2);
  /* A new total while busy cannot be queued for later execution. */
  f.right=7;
  for(t=6850;t<7850;t+=50)assert(!finger_gate_update(&g,&f,t,0));
  for(t=7850;t<8450;t+=50)assert(!finger_gate_update(&g,&f,t,1));
  assert(finger_gate_update(&g,&f,8450,1)==3);
  puts("FINGER_STREAM_PASS: 1024 masks, stable totals, 3+3/4+2/5+1, no repeats, busy and stale input");
  return 0;
}
