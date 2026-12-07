#include "btl-network.h"
#include "net/ip/simple-udp.h"
#include "light-model.h"
#include <stdio.h>
#include <string.h>
PROCESS(traffic_process,"BTL optional UDP load");
AUTOSTART_PROCESSES(&traffic_process);
static struct simple_udp_connection background;
PROCESS_THREAD(traffic_process,ev,data) {
#if BG_PPS > 0
  static struct etimer timer;
  static uint8_t payload[BG_BYTES];
  static uip_ipaddr_t root;
  static uint16_t remainder;
  static uint32_t sent;
  static clock_time_t period;
#endif
  PROCESS_BEGIN();
  if(node_id!=8 || !network_init()) PROCESS_EXIT();
  if(!simple_udp_register(&background,BG_PORT,NULL,BG_PORT,NULL)) {
    printf("BTL,FATAL,UDP,8\n");PROCESS_EXIT();
  }
#if BG_PPS > 0
  node_address(&root,1);memset(payload,0xA5,sizeof(payload));payload[0]=0xB7;
  etimer_set(&timer,(WARMUP_SECONDS-30)*CLOCK_SECOND);
  PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
  while(1) {
    period=CLOCK_SECOND/BG_PPS;remainder+=CLOCK_SECOND%BG_PPS;
    if(remainder>=BG_PPS) {++period;remainder-=BG_PPS;}
    if(period<1) period=1;
    etimer_set(&timer,period);
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
    ++sent;wire_put_u16(payload+1,(uint16_t)sent);
    simple_udp_sendto(&background,payload,sizeof(payload),&root);
  }
#else
  printf("BTL,LOAD_OFF,8\n");
#endif
  PROCESS_END();
}
