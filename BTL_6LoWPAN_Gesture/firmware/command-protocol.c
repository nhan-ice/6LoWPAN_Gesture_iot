#include "command-protocol.h"
#include <stdio.h>
#include <string.h>

const char *command_name(uint8_t op) {
  switch(op) {
  case OP_ON: return "ON";
  case OP_OFF: return "OFF";
  case OP_UP: return "BRIGHT_UP";
  case OP_DOWN: return "BRIGHT_DOWN";
  case OP_MODE: return "MODE";
  case OP_TOGGLE: return "GROUP_TOGGLE";
  default: return NULL;
  }
}
static int valid_command(const command_t *c) {
  return c && c->seq && command_name(c->op) && c->arg<=100 &&
    ((c->op==OP_UP || c->op==OP_DOWN) || c->arg==0);
}
static int valid_ack(const command_ack_t *a) {
  return a && a->seq && a->node>=3 && a->node<=7 && command_name(a->op) &&
    a->state.on<=1 && a->state.brightness<=100 && a->state.mode<=2 &&
    a->status<=APPLY_DUPLICATE;
}
int command_encode(char *out,size_t cap,const command_t *c) {
  int n;
  if(!out || !cap || !valid_command(c)) return -1;
  n=snprintf(out,cap,"seq=%u&cmd=%s&trial=%u&arg=%u",
             c->seq,command_name(c->op),c->trial,c->arg);
  return n>=0 && (size_t)n<cap ? n : -1;
}
static int copy_text(char *out,size_t cap,const uint8_t *data,size_t len) {
  size_t i;
  if(!data || !len || len>=cap) return 0;
  for(i=0;i<len;i++) if(data[i]<33 || data[i]>126) return 0;
  memcpy(out,data,len);out[len]=0;return 1;
}
/* No sscanf/atoi: reject overflow, signs, whitespace and trailing garbage. */
static int number(const char *s,uint16_t *out) {
  uint32_t v=0;
  if(!*s) return 0;
  for(;*s;s++) {
    if(*s<'0' || *s>'9') return 0;
    v=v*10+(unsigned)(*s-'0');
    if(v>65535) return 0;
  }
  *out=(uint16_t)v;return 1;
}
static int field(char **cursor,char **key,char **value) {
  char *end,*eq;
  if(!*cursor || !**cursor) return 0;
  *key=*cursor;end=strchr(*key,'&');
  if(end) {
    if(!end[1]) return -1;
    *end=0;*cursor=end+1;
  } else *cursor=NULL;
  eq=strchr(*key,'=');
  if(!eq || eq==*key || !eq[1] || strchr(eq+1,'=')) return -1;
  *eq=0;*value=eq+1;return 1;
}
int command_decode(const uint8_t *data,size_t len,command_t *out) {
  char text[COMMAND_TEXT_CAP],*cursor=text,*key,*value;
  command_t c;
  uint16_t v;
  unsigned seen=0,bit;
  int result;
  memset(&c,0,sizeof(c));
  if(!out || !copy_text(text,sizeof(text),data,len)) return 0;
  while((result=field(&cursor,&key,&value))>0) {
    if(!strcmp(key,"cmd")) {
      uint8_t op;
      bit=2;c.op=0;
      for(op=OP_OFF;op<=OP_TOGGLE;op++)
        if(!strcmp(value,command_name(op))) c.op=op;
      if(!c.op) return 0;
    } else {
      if(!number(value,&v)) return 0;
      if(!strcmp(key,"seq")) {bit=1;c.seq=v;}
      else if(!strcmp(key,"trial")) {bit=4;c.trial=v;}
      else if(!strcmp(key,"arg")) {
        bit=8;if(v>100) return 0;c.arg=(uint8_t)v;
      } else return 0;
    }
    if(seen&bit) return 0;
    seen|=bit;
  }
  if(result<0 || (seen&3)!=3) return 0;
  /* Accept the donor's seq=N&cmd=NAME form too. */
  if(!(seen&8) && (c.op==OP_UP || c.op==OP_DOWN)) c.arg=20;
  if(!valid_command(&c)) return 0;
  *out=c;return 1;
}
int command_ack_encode(char *out,size_t cap,const command_ack_t *a) {
  int n;
  if(!out || !cap || !valid_ack(a)) return -1;
  n=snprintf(out,cap,"seq=%u&node=%u&op=%u&on=%u&bri=%u&mode=%u&status=%u",
    a->seq,a->node,a->op,a->state.on,a->state.brightness,a->state.mode,a->status);
  return n>=0 && (size_t)n<cap ? n : -1;
}
int command_ack_decode(const uint8_t *data,size_t len,command_ack_t *out) {
  char text[ACK_TEXT_CAP],*cursor=text,*key,*value;
  command_ack_t a;
  uint16_t v;
  unsigned seen=0,bit;
  int result;
  memset(&a,0,sizeof(a));
  if(!out || !copy_text(text,sizeof(text),data,len)) return 0;
  while((result=field(&cursor,&key,&value))>0) {
    if(!number(value,&v)) return 0;
    if(!strcmp(key,"seq")) {bit=1;a.seq=v;}
    else {
      if(v>255) return 0;
      if(!strcmp(key,"node")) {bit=2;a.node=(uint8_t)v;}
      else if(!strcmp(key,"op")) {bit=4;a.op=(uint8_t)v;}
      else if(!strcmp(key,"on")) {bit=8;a.state.on=(uint8_t)v;}
      else if(!strcmp(key,"bri")) {bit=16;a.state.brightness=(uint8_t)v;}
      else if(!strcmp(key,"mode")) {bit=32;a.state.mode=(uint8_t)v;}
      else if(!strcmp(key,"status")) {bit=64;a.status=(uint8_t)v;}
      else return 0;
    }
    if(seen&bit) return 0;
    seen|=bit;
  }
  if(result<0 || seen!=127 || !valid_ack(&a)) return 0;
  *out=a;return 1;
}
int command_ack_matches(const command_ack_t *a,const command_t *c,uint8_t target) {
  return valid_ack(a) && valid_command(c) && a->seq==c->seq &&
    a->node==target && a->op==c->op;
}
uint8_t command_apply(light_model_t *lamp,const command_t *c) {
  uint8_t internal[REQUEST_LEN]={0};
  if(!lamp || !valid_command(c)) return APPLY_INVALID;
  internal[0]=WIRE_VERSION;internal[1]=c->op;
  wire_put_u16(internal+2,c->seq);wire_put_u16(internal+4,c->trial);
  internal[6]=c->arg;
  return light_apply(lamp,internal,sizeof(internal));
}
