/* Integrated from donor edge-mock.c: CoAP /light/cmd, recognition runs here.
 * MOCK_COMMANDS=0 is the default: never substitute truth for recognition.
 * No external camera, socket, serial input or host-to-VM bridge.
 */
#include "btl-network.h"
#include "gesture.h"
#include "command-protocol.h"
#include "er-coap-engine.h"
#include "net/rpl/rpl.h"
#include <stdio.h>
#define SAMPLE_TICKS ((CLOCK_SECOND*SAMPLE_PERIOD_MS+999UL)/1000UL)
#define SAMPLE_PERIOD_US ((uint32_t)SAMPLE_TICKS*1000000UL/CLOCK_SECOND)
PROCESS(edge_process,"BTL gesture and CoAP client");
AUTOSTART_PROCESSES(&edge_process);
static sample_t generated[SAMPLE_COUNT], captured[SAMPLE_COUNT];
static features_t features;
static uint16_t trial, sequence;
static uint8_t truth,predicted,target,op,argument,got_reply;
static char body[COMMAND_TEXT_CAP];
static uint8_t token[2];
static command_t command;
static coap_packet_t request[1];
static uip_ipaddr_t destination;

static void response_handler(void *response)
{
  const uint8_t *p=NULL;
  int len;
  command_ack_t ack;
  coap_packet_t *packet=(coap_packet_t *)response;
  if(response==NULL) return;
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

PROCESS_THREAD(edge_process,ev,data)
{
  static struct etimer timer;
  static uint8_t sample_index,first_target,last_target,all_ok;
  static int body_len;
  PROCESS_BEGIN();
  if(node_id!=2 || !network_init()) PROCESS_EXIT();
  coap_init_engine();
  printf("BTL,TRANSPORT,CONTIKI3_TEXT_V1,CoAP,UDP,5683,/%s\n",COMMAND_URI);
  printf("BTL,CFG,%u,%u,%u,%u,%u,%lu,%lu\n",BG_PPS,TEST_TRIALS,
         DATA_SEED,NOISE_LEVEL,MOCK_COMMANDS,(unsigned long)CLOCK_SECOND,
         (unsigned long)SAMPLE_TICKS);
  printf("BTL,INPUT,FLEXIBLE_V4,%u,%u,%lu\n",SAMPLE_COUNT,FINGER_COUNT,
         (unsigned long)SAMPLE_PERIOD_US);
  etimer_set(&timer,WARMUP_SECONDS*CLOCK_SECOND);
  PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
  if(rpl_get_any_dag()==NULL) {
    printf("BTL,FATAL,NO_RPL_DAG,2\n");PROCESS_EXIT();
  }
  for(trial=0; trial<TEST_TRIALS; ++trial) {
    truth=1+trial%6;
    printf("BTL,BEGIN,%u,%u\n",trial,truth);
    gesture_generate(truth,trial,DATA_SEED,NOISE_LEVEL,generated);
    for(sample_index=0; sample_index<SAMPLE_COUNT; ++sample_index) {
      etimer_set(&timer,SAMPLE_TICKS);
      PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
      captured[sample_index]=generated[sample_index];
#if TRACE_SAMPLES
      printf("BTL,FINGER_SAMPLE,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",trial,sample_index,
             captured[sample_index].extension[0],captured[sample_index].extension[1],
             captured[sample_index].extension[2],captured[sample_index].extension[3],
             captured[sample_index].extension[4],captured[sample_index].extension[5],
             captured[sample_index].extension[6],captured[sample_index].extension[7],
             captured[sample_index].extension[8],captured[sample_index].extension[9]);
#endif
    }
    predicted=gesture_classify(captured,SAMPLE_PERIOD_US,&features);
#if MOCK_COMMANDS
    /* Only for isolating the network; NEVER report as recognition accuracy. */
    predicted=truth;
#endif
    printf("BTL,GESTURE,%u,%u,%u,%u,%u,%u,%u,%u,%lu,%u,%u\n",
           trial,truth,predicted,features.fingers,features.hold_ms,
           features.held_samples,features.released,features.reject_reason,
           (unsigned long)SAMPLE_PERIOD_US,features.right_fingers,features.left_fingers);
    all_ok=0;
    if(predicted!=G_UNKNOWN) {
      op=light_op_for_number(predicted);
      argument=(op==OP_UP || op==OP_DOWN) ? 20 : 0;
      first_target=predicted==G_SIX ? 3 : 3+(trial/6)%5;
      last_target=predicted==G_SIX ? 7 : first_target;
      all_ok=1;
      for(target=first_target; target<=last_target; ++target) {
        ++sequence;
        command.seq=sequence;command.trial=trial;
        command.op=op;command.arg=argument;
        body_len=command_encode(body,sizeof(body),&command);
        if(body_len<0) {printf("BTL,FATAL,ENCODE\n");PROCESS_EXIT();}
        wire_put_u16(token,sequence);
        node_address(&destination,target);
        coap_init_message(request,COAP_TYPE_CON,COAP_POST,0);
        coap_set_header_uri_path(request,COMMAND_URI);
        coap_set_header_content_format(request,TEXT_PLAIN);
        coap_set_token(request,token,sizeof(token));
        coap_set_payload(request,body,body_len);
        printf("BTL,TX_TEXT,%u,%u,%s\n",sequence,target,body);
        got_reply=0;
        printf("BTL,SEND,%u,%u,%u,%u,%u\n",sequence,target,trial,op,argument);
        COAP_BLOCKING_REQUEST(&destination,UIP_HTONS(COAP_DEFAULT_PORT),
                              request,response_handler);
        /* Classic 3.0 may exit without calling handler on timeout. */
        if(!got_reply) {
          all_ok=0; printf("BTL,FAIL,%u,%u,%u\n",sequence,target,trial);
        }
        etimer_set(&timer,CLOCK_SECOND/4);
        PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
      }
    }
    printf("BTL,END,%u,%u,%u,%u\n",trial,truth,predicted,all_ok);
    etimer_set(&timer,2*CLOCK_SECOND);
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
  }
  printf("BTL,DONE,%u,%u\n",TEST_TRIALS,sequence);
  PROCESS_END();
}

