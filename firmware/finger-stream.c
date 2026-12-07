#include "finger-stream.h"
#include <string.h>
uint8_t finger_total(uint8_t r,uint8_t l) {
  uint8_t n=0;
  if(r>31 || l>31) return 255;
  while(r) {n+=r&1;r>>=1;}
  while(l) {n+=l&1;l>>=1;}
  return n;
}
int finger_frame_parse(const char *line,finger_frame_t *out) {
  uint32_t values[6],v;
  unsigned i;
  const char *p=line;
  if(!p || !out || p[0]!='F' || p[1]!=',') return 0;
  p+=2;
  for(i=0;i<6;i++) {
    v=0;if(*p<'0' || *p>'9') return 0;
    while(*p>='0' && *p<='9') {
      if(v>214748364UL || (v==214748364UL && *p>'7')) return 0;
      v=v*10+(uint32_t)(*p++-'0');
    }
    values[i]=v;
    if(i<5) {if(*p++!=',') return 0;}
    else if(*p) return 0;
  }
  if(values[1]>1 || values[2]>31 || values[3]>31 ||
     !(values[4]==0 || (values[4]>=3 && values[4]<=7)) ||
     values[5]<1 || values[5]>100) return 0;
  if(!values[1] && (values[2] || values[3])) return 0;
  out->frame=values[0];out->present=(uint8_t)values[1];
  out->right=(uint8_t)values[2];out->left=(uint8_t)values[3];
  out->target=(uint8_t)values[4];out->step=(uint8_t)values[5];
  return 1;
}
void finger_gate_init(finger_gate_t *g) {memset(g,0,sizeof(*g));}
uint8_t finger_gate_update(finger_gate_t *g,const finger_frame_t *f,
                          uint32_t now,uint8_t enabled) {
  uint8_t n,target,step;
  if(!g || !f) return 0;
  if(g->have_time && (uint32_t)(now-g->last_time)>FINGER_GAP_MS) {
    /* An input outage cannot prove a hand release: retain last command. */
    g->candidate=0;g->candidate_frame=0;g->releasing=0;
  }
  g->have_time=1;g->last_time=now;
  n=f->present ? finger_total(f->right,f->left) : 0;
  if(n==0) {
    g->candidate=0;g->candidate_frame=0;
    if(!g->releasing) {g->releasing=1;g->release_since=now;}
    else if((uint32_t)(now-g->release_since)>=FINGER_RELEASE_MS) g->last=0;
    return 0;
  }
  g->releasing=0;
  if(n>6 || !enabled) {g->candidate=0;g->candidate_frame=0;return 0;}
  target=n==6 ? 0 : f->target;
  step=n==3 || n==4 ? f->step : 0;
  if(n!=g->candidate || target!=g->candidate_target || step!=g->candidate_step) {
    g->candidate=n;g->candidate_target=target;g->candidate_step=step;
    g->since=now;g->candidate_frame=f->frame;return 0;
  }
  if((uint32_t)(now-g->since)<FINGER_STABLE_MS) return 0;
  if(n==g->last && target==g->last_target && step==g->last_step) return 0;
  g->last=n;g->last_target=target;g->last_step=step;return n;
}
