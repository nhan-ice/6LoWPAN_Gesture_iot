#include "gesture.h"
/* Test generator only. Its label is never passed to gesture_classify. */
static uint32_t rng;
static uint16_t rnd(void)
{
  rng=rng*1664525UL+1013904223UL;
  return (uint16_t)(rng>>16);
}
static int16_t jitter(uint16_t n)
{
  return (int16_t)((int32_t)(rnd()%(2UL*n+1))-n);
}
void gesture_generate(uint8_t truth,uint16_t trial,uint16_t seed,
                      uint16_t noise,sample_t *s)
{
  uint8_t i,j,start,length;
  uint16_t mask=0;
  uint8_t pool[FINGER_COUNT],k,t;
  uint8_t closed[FINGER_COUNT],opened[FINGER_COUNT];
  int16_t v;
  rng=((uint32_t)seed<<16)^((uint32_t)trial*7919UL+17);
  for(j=0;j<FINGER_COUNT;j++) pool[j]=j;
  /* Draw any subset of the 10 fingers, including 3+3 and 4+2 for six. */
  for(j=0;j<truth && j<6;j++) {
    k=(uint8_t)(j+rnd()%(FINGER_COUNT-j));
    t=pool[j];pool[j]=pool[k];pool[k]=t;
    mask|=(uint16_t)(1U<<pool[j]);
  }
  start=(uint8_t)(4+rnd()%3);
  length=(uint8_t)(10+rnd()%29); /* 500..1900 ms, independent of label */
  for(j=0;j<FINGER_COUNT;++j) {
    closed[j]=(uint8_t)(8+rnd()%13);
    opened[j]=(uint8_t)(80+rnd()%13);
  }
  for(i=0;i<SAMPLE_COUNT;++i) {
    for(j=0;j<FINGER_COUNT;++j) {
      v=(i>=start && i<start+length && (mask&(1U<<j)))
        ? opened[j] : closed[j];
      v+=jitter(noise);
      if(v<0) v=0;
      if(v>100) v=100;
      s[i].extension[j]=(uint8_t)v;
    }
  }
}
