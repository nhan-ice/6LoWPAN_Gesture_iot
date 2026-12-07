#include "gesture.h"
#include <string.h>
static uint8_t median3(uint8_t a, uint8_t b, uint8_t c)
{
  uint8_t t;
  if(a>b) { t=a; a=b; b=t; }
  if(b>c) { t=b; b=c; c=t; }
  if(a>b) b=a;
  return b;
}
static uint8_t reject(features_t *f, uint8_t reason)
{
  f->reject_reason=reason;
  return G_UNKNOWN;
}
uint8_t gesture_classify(const sample_t *s, uint32_t period_us, features_t *f)
{
  uint8_t count[SAMPLE_COUNT], right[SAMPLE_COUNT], state[FINGER_COUNT];
  uint8_t i,j,v,n,start,end;
  uint32_t duration;
  if(f==0) return G_UNKNOWN;
  memset(f,0,sizeof(*f));
  if(s==0 || period_us<1000 || period_us>100000)
    return reject(f,REJECT_INPUT);
  memset(state,2,sizeof(state)); /* 2 = not yet known */
  for(i=0;i<SAMPLE_COUNT;++i) {
    n=0;
    right[i]=0;
    for(j=0;j<FINGER_COUNT;++j) {
      if(s[i].extension[j]>100) return reject(f,REJECT_INPUT);
      /* Causal median: repeat sample 0 at the left boundary. */
      v=median3(s[i].extension[j],
                s[i ? i-1 : 0].extension[j],
                s[i>1 ? i-2 : 0].extension[j]);
      if(v>=FINGER_OPEN_MIN) state[j]=1;
      else if(v<=FINGER_CLOSED_MAX) state[j]=0;
      /* In (30,70), keep the previous known state (hysteresis). */
      if(state[j]==2) return reject(f,REJECT_INPUT);
      n+=state[j];
      if(j<FINGERS_PER_HAND) right[i]+=state[j];
    }
    count[i]=n;
  }
  if(count[0] || count[1] || count[2]) return reject(f,REJECT_START);
  i=3;
  while(i<SAMPLE_COUNT && count[i]==0) ++i;
  if(i==SAMPLE_COUNT) return reject(f,REJECT_IDLE);
  f->fingers=count[i];
  f->right_fingers=right[i];
  f->left_fingers=(uint8_t)(count[i]-right[i]);
  if(f->fingers>6) return reject(f,REJECT_COUNT);
  /* Any subset of fingers on either hand; only the total selects a command. */
  start=i;
  while(i<SAMPLE_COUNT && count[i]==f->fingers) ++i;
  end=i; /* Exclusive end: duration counts active sample intervals. */
  f->start_index=start; f->end_index=end;
  f->held_samples=(uint8_t)(end-start);
  duration=(uint32_t)f->held_samples*period_us;
  f->hold_ms=(uint16_t)(duration/1000);
  if(end==SAMPLE_COUNT) return reject(f,REJECT_RELEASE);
  if(count[end]!=0) return reject(f,REJECT_CHANGE);
  if(SAMPLE_COUNT-end<3) return reject(f,REJECT_RELEASE);
  for(i=end;i<SAMPLE_COUNT;++i)
    if(count[i]!=0) return reject(f,REJECT_CHANGE);
  f->released=1;
  if(duration<300000UL) return reject(f,REJECT_SHORT);
  if(duration>2400000UL) return reject(f,REJECT_LONG);
  /* Duration is a validity check only, never a second gesture class. */
  return f->fingers;
}
