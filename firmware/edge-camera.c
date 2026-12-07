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
static uint32_t pending_start_frame;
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
    printf("BTL,BAD_ACK,%u,%u,%u\n",command.seq,target,packet->code);return;
  }
  got_reply=1;
  printf("BTL,ACK,%u,%u,%u,%u,%u,%u,%u\n",command.seq,target,command.trial,
    ack.state.on,ack.state.brightness,ack.state.mode,ack.status);
}
PROCESS_THREAD(camera_input_process,ev,data) {
  static finger_frame_t frame;
  static finger_frame_t displayed;
  static uint8_t have_displayed;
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
    /* Observe changed inputs for the dashboard; no extra radio commands and
     * no change to gate stability/release/busy rules. */
    if(!have_displayed || frame.present!=displayed.present ||
       frame.right!=displayed.right || frame.left!=displayed.left ||
       frame.target!=displayed.target || frame.step!=displayed.step) {
      printf("CAM,INPUT,%lu,%u,%u,%u,%u,%u\n",(unsigned long)frame.frame,
        frame.present,frame.right,frame.left,frame.target,frame.step);
      displayed=frame;have_displayed=1;
    }
    if(number) {
      pending=frame;pending_number=number;pending_ready=1;busy=1;
      pending_start_frame=gate.candidate_frame;
      process_poll(&edge_camera_process);
    }
  }
  PROCESS_END();
}
PROCESS_THREAD(edge_camera_process,ev,data) {
  static struct etimer timer;
  static finger_frame_t current;
  static uint32_t current_start_frame;
  static uint8_t number,first,last,ok,expected;
  static uint8_t previous_first,previous_last;
  static int body_len;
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
  /* Cooja's mote attributes/relations are emitted by the mote itself. The
   * camera report window only observes BTL/CAM logs and cannot own the map. */
  printf("#A Role=EDGE | AI ready\n");
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(pending_ready);
    current=pending;number=pending_number;pending_ready=0;
    current_start_frame=pending_start_frame;
    if(sequence>65530 || trial==65535) {
      printf("BTL,FATAL,RESTART_SIMULATION\n");PROCESS_EXIT();
    }
    ++trial;
    first=number==6 || current.target==0 ? 3 : current.target;
    last=number==6 || current.target==0 ? 7 : first;
    ok=0;expected=last-first+1;
    /* Keep frame/trial correlation out of the radio payload. The Cooja
     * observer uses the first candidate frame to include the stable hold. */
    printf("CAM,DETECT,%lu,%u,%u,%u,%u,%u,%u,%lu\n",(unsigned long)current.frame,
      number,current.right,current.left,current.target,current.step,trial,
      (unsigned long)current_start_frame);
    printf("#A Gesture=%u (%u + %u)\n",number,
      finger_total(current.right,0),finger_total(current.left,0));
    printf("#A ACK=0/%u\n",expected);
    /* Blue arrows show the destinations of this gesture's CoAP commands.
     * Clear the previous gesture so a single-target command shows one arrow.
     * They are logical endpoints, not claims about individual radio hops. */
    if(previous_first>=3) {
      for(target=previous_first;target<=previous_last;target++)
        printf("#L %u 0\n",target);
    }
    previous_first=first;previous_last=last;
    /* The configured camera topologies put Root 1 in Edge 2's radio range. */
    printf("#L 1 1;blue\n");
    /* Classic Contiki 3.0 shares one Erbium CoAP engine and radio queue.
     * Keep one CON transaction outstanding to avoid losing a deep-route mote.
     * Every receipt still uses the same camera recognition anchor in Cooja. */
    for(target=first;target<=last;target++) {
      command.seq=++sequence;command.trial=trial;
      command.op=light_op_for_number(number);
      command.arg=number==3 || number==4 ? current.step : 0;
      body_len=command_encode(body,sizeof(body),&command);
      if(body_len<0) {printf("BTL,FATAL,ENCODE\n");PROCESS_EXIT();}
      wire_put_u16(token,command.seq);
      node_address(&destination,target);
      coap_init_message(request,COAP_TYPE_CON,COAP_POST,0);
      coap_set_header_uri_path(request,COMMAND_URI);
      coap_set_header_content_format(request,TEXT_PLAIN);
      coap_set_token(request,token,sizeof(token));
      coap_set_payload(request,body,body_len);
      printf("BTL,TX_TEXT,%u,%u,%s\n",command.seq,target,body);
      got_reply=0;
      printf("BTL,SEND,%u,%u,%u,%u,%u\n",command.seq,target,trial,
        command.op,command.arg);
      printf("#L %u 1;blue\n",target);
      COAP_BLOCKING_REQUEST(&destination,UIP_HTONS(COAP_DEFAULT_PORT),
                            request,response_handler);
      if(got_reply) ++ok;
      else printf("BTL,FAIL,%u,%u,%u\n",command.seq,target,trial);
      printf("#A ACK=%u/%u\n",ok,expected);
    }
    printf("CAM,RESULT,%lu,%u,%u,%u\n",(unsigned long)current.frame,number,ok,expected);
    busy=0;
  }
  PROCESS_END();
}
