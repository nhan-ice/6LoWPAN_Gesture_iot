/* Webcam feature input is local to the same Linux VM, through Cooja's
 * in-process serial interface. No TCP socket or Windows-to-VM bridge.
 * Radio path remains donor CoAP /light/cmd -> UDP -> IPv6/RPL/6LoWPAN.
 */
#include "btl-network.h"
#include "command-protocol.h"
#include "finger-stream.h"
#include "er-coap-engine.h"
#include "net/rpl/rpl.h"
#include "dev/serial-line.h"
#include <stdio.h>
PROCESS(edge_camera_process,"BTL live camera CoAP client");
PROCESS(camera_input_process,"Local camera feature input");
AUTOSTART_PROCESSES(&edge_camera_process);
static finger_gate_t gate;
static finger_frame_t pending;
static uint8_t pending_number,pending_ready,busy=1;
static uint16_t sequence,trial;
static uint8_t target,got_reply;
static command_t command;
static char body[COMMAND_TEXT_CAP];
static uint8_t token[2];
static coap_packet_t request[1];
static uip_ipaddr_t destination;

static void response_handler(void *response) {
  const uint8_t *p=NULL;
  int len;
  command_ack_t ack;
  coap_packet_t *packet=(coap_packet_t *)response;
  if(!response) return;
  len=coap_get_payload(response,&p);
  if(packet->code!=CHANGED_2_04 || len<=0 ||
     !command_ack_decode(p,(size_t)len,&ack) ||
     !command_ack_matches(&ack,&command,target)) {
    printf("BTL,BAD_ACK,%u,%u,%u\n",sequence,target,packet->code);return;
  }
  got_reply=1;
  printf("BTL,ACK,%u,%u,%u,%u,%u,%u,%u\n",sequence,target,trial,
    ack.state.on,ack.state.brightness,ack.state.mode,ack.status);
}
PROCESS_THREAD(camera_input_process,ev,data) {
  static finger_frame_t frame;
  static uint8_t number;
  static uint32_t now;
  PROCESS_BEGIN();
  finger_gate_init(&gate);
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(ev==serial_line_event_message);
    if(!finger_frame_parse((const char *)data,&frame)) {
      printf("CAM,BAD_FRAME\n");continue;
    }
    now=(uint32_t)(clock_time()/CLOCK_SECOND)*1000UL+
        (uint32_t)(clock_time()%CLOCK_SECOND)*1000UL/CLOCK_SECOND;
    number=finger_gate_update(&gate,&frame,now,!busy);
    if(number) {
      pending=frame;pending_number=number;pending_ready=1;busy=1;
      process_poll(&edge_camera_process);
    }
  }
  PROCESS_END();
}
PROCESS_THREAD(edge_camera_process,ev,data) {
  static struct etimer timer;
  static finger_frame_t current;
  static uint8_t number,first,last,ok,expected;
  static int length;
  PROCESS_BEGIN();
  if(node_id!=2 || !network_init()) PROCESS_EXIT();
  coap_init_engine();
  process_start(&camera_input_process,NULL);
  printf("BTL,TRANSPORT,CONTIKI3_TEXT_V1,CoAP,UDP,5683,/%s\n",COMMAND_URI);
  printf("BTL,INPUT,CAMERA_FLEX_V1,LOCAL_VM\n");
  etimer_set(&timer,WARMUP_SECONDS*CLOCK_SECOND);
  PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
  if(!rpl_get_any_dag()) {printf("BTL,FATAL,NO_RPL_DAG,2\n");PROCESS_EXIT();}
  busy=0;printf("CAM,READY\n");
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(pending_ready);
    current=pending;number=pending_number;pending_ready=0;
    if(sequence>65530 || trial==65535) {
      printf("BTL,FATAL,RESTART_SIMULATION\n");PROCESS_EXIT();
    }
    ++trial;
    command.op=light_op_for_number(number);
    command.arg=number==3 || number==4 ? current.step : 0;
    command.trial=trial;
    first=number==6 || current.target==0 ? 3 : current.target;
    last=number==6 || current.target==0 ? 7 : first;
    ok=0;expected=last-first+1;
    printf("CAM,DETECT,%lu,%u,%u,%u,%u,%u\n",(unsigned long)current.frame,
      number,current.right,current.left,current.target,current.step);
    for(target=first;target<=last;target++) {
      command.seq=++sequence;
      length=command_encode(body,sizeof(body),&command);
      if(length<0) {printf("BTL,FATAL,ENCODE\n");PROCESS_EXIT();}
      wire_put_u16(token,sequence);node_address(&destination,target);
      coap_init_message(request,COAP_TYPE_CON,COAP_POST,0);
      coap_set_header_uri_path(request,COMMAND_URI);
      coap_set_header_content_format(request,TEXT_PLAIN);
      coap_set_token(request,token,sizeof(token));coap_set_payload(request,body,length);
      got_reply=0;
      printf("BTL,TX_TEXT,%u,%u,%s\n",sequence,target,body);
      printf("BTL,SEND,%u,%u,%u,%u,%u\n",sequence,target,trial,command.op,command.arg);
      COAP_BLOCKING_REQUEST(&destination,UIP_HTONS(COAP_DEFAULT_PORT),request,response_handler);
      if(got_reply) ++ok;
      else printf("BTL,FAIL,%u,%u,%u\n",sequence,target,trial);
      etimer_set(&timer,CLOCK_SECOND/4);
      PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
    }
    printf("CAM,RESULT,%lu,%u,%u,%u\n",(unsigned long)current.frame,number,ok,expected);
    busy=0;
  }
  PROCESS_END();
}
