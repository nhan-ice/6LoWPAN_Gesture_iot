#include "light-model.h"
#include <string.h>
uint16_t wire_u16(const uint8_t *p) { return ((uint16_t)p[0]<<8)|p[1]; }
void wire_put_u16(uint8_t *p, uint16_t x) { p[0]=(uint8_t)(x>>8); p[1]=(uint8_t)x; }
void light_init(light_model_t *m) { memset(m,0,sizeof(*m)); m->state.brightness=70; }
uint8_t light_op_for_number(uint8_t number)
{
  switch(number) {
  case 1: return OP_ON;
  case 2: return OP_OFF;
  case 3: return OP_UP;
  case 4: return OP_DOWN;
  case 5: return OP_MODE;
  case 6: return OP_TOGGLE;
  default: return 0;
  }
}
uint8_t light_apply(light_model_t *m, const uint8_t *p, unsigned len)
{
  uint16_t seq, v;
  if(len!=REQUEST_LEN || p[0]!=WIRE_VERSION || p[1]<OP_OFF ||
     p[1]>OP_TOGGLE || p[7]!=0 || p[6]>100) return APPLY_INVALID;
  if((p[1]!=OP_UP && p[1]!=OP_DOWN) && p[6]!=0) return APPLY_INVALID;
  seq=wire_u16(p+2);
  if(seq==0) return APPLY_INVALID;
  if(m->has_last && seq==m->last_seq)
    return memcmp(m->last_request,p,REQUEST_LEN)==0 ? APPLY_DUPLICATE : APPLY_INVALID;
  /* Single Edge, monotonically increasing sequence, no wrap within a run. */
  if(m->has_last && seq<m->last_seq) return APPLY_STALE;
  switch(p[1]) {
  case OP_OFF: m->state.on=0; break;
  case OP_ON: m->state.on=1; break;
  case OP_UP:
    v=(uint16_t)m->state.brightness+p[6];
    m->state.brightness=(uint8_t)(v>100 ? 100 : v); break;
  case OP_DOWN:
    m->state.brightness=m->state.brightness>p[6] ? m->state.brightness-p[6] : 0; break;
  case OP_MODE: m->state.mode=(m->state.mode+1)%3; break;
  case OP_TOGGLE: m->state.on=!m->state.on; break;
  }
  m->last_seq=seq; m->has_last=1;
  memcpy(m->last_request,p,REQUEST_LEN);
  return APPLY_OK;
}
