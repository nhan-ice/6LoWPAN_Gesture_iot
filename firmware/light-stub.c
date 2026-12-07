/* Donor /light/cmd server, now connected to the BTL's actual lamp model. */
#include "btl-network.h"
#include "command-protocol.h"
#include "rest-engine.h"
#include "dev/leds.h"
#include <stdio.h>
#define UIP_IP_BUF ((struct uip_ip_hdr *)&uip_buf[UIP_LLH_LEN])
PROCESS(light_process,"BTL light and router");
AUTOSTART_PROCESSES(&light_process);
static light_model_t lamp;
static char reply[ACK_TEXT_CAP];
static void report_light(void) {
  printf("#A Light=%u | %s\n",node_id-2,lamp.state.on ? "ON" : "OFF");
  printf("#A Level=%u%% | Mode %u\n",lamp.state.brightness,lamp.state.mode);
}

static void light_post(void *request,void *response,uint8_t *buffer,
                       uint16_t preferred,int32_t *offset) {
  const uint8_t *payload=NULL;
  int len,n;
  uint8_t status,hops,ttl;
  command_t cmd;
  command_ack_t ack;
  light_state_t before;
  uip_ipaddr_t edge;
  (void)buffer;(void)preferred;(void)offset;
  node_address(&edge,2);
  if(!uip_ipaddr_cmp(&UIP_IP_BUF->srcipaddr,&edge)) {
    REST.set_response_status(response,REST.status.FORBIDDEN);return;
  }
  len=REST.get_request_payload(request,&payload);
  if(len<=0 || !command_decode(payload,(size_t)len,&cmd)) {
    printf("BTL,BAD_CMD,%u,%u\n",node_id,APPLY_INVALID);
    REST.set_response_status(response,REST.status.BAD_REQUEST);return;
  }
  ttl=UIP_IP_BUF->ttl;
  hops=ttl>0 && ttl<=INITIAL_HOP_LIMIT ? INITIAL_HOP_LIMIT-ttl+1 : 0;
  before=lamp.state;status=command_apply(&lamp,&cmd);
  if(status>=APPLY_INVALID) {
    printf("BTL,BAD_CMD,%u,%u\n",node_id,status);
    REST.set_response_status(response,REST.status.BAD_REQUEST);return;
  }
  printf("BTL,APPLY,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
    node_id,cmd.seq,cmd.trial,cmd.op,cmd.arg,before.on,before.brightness,
    before.mode,lamp.state.on,lamp.state.brightness,lamp.state.mode,hops,status);
  report_light();
  ack.seq=cmd.seq;ack.node=(uint8_t)node_id;ack.op=cmd.op;
  ack.status=status;ack.state=lamp.state;
  n=command_ack_encode(reply,sizeof(reply),&ack);
  if(n<0) {REST.set_response_status(response,REST.status.INTERNAL_SERVER_ERROR);return;}
  REST.set_response_status(response,REST.status.CHANGED);
  REST.set_header_content_type(response,REST.type.TEXT_PLAIN);
  REST.set_response_payload(response,reply,n);
}
RESOURCE(light_resource,"title=\"BTL light command\";rt=\"Control\"",
         NULL,light_post,NULL,NULL);

PROCESS_THREAD(light_process,ev,data) {
  static struct etimer timer;
  static uint8_t blink,mask;
  PROCESS_BEGIN();
  if(node_id<3 || node_id>7 || !network_init()) PROCESS_EXIT();
  light_init(&lamp);rest_init_engine();
  rest_activate_resource(&light_resource,COMMAND_URI);
  printf("BTL,RESOURCE,%u,POST,/%s\n",node_id,COMMAND_URI);
  printf("BTL,STATE,%u,%u,%u,%u\n",node_id,lamp.state.on,lamp.state.brightness,lamp.state.mode);
  report_light();
  etimer_set(&timer,CLOCK_SECOND/4);
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
    blink=!blink;mask=0;
    if(lamp.state.on && lamp.state.brightness>0) {
      if(lamp.state.mode==0) mask=LEDS_RED;
      if(lamp.state.mode==1) mask=LEDS_GREEN;
      if(lamp.state.mode==2 && blink) mask=LEDS_ALL;
    }
    leds_set(mask);etimer_reset(&timer);
  }
  PROCESS_END();
}
