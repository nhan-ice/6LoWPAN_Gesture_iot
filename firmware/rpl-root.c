/* Root from btl-6lowpan-contiki3, with checked initialization and load sink. */
#include "btl-network.h"
#include "net/rpl/rpl.h"
#include "net/ip/simple-udp.h"
#include <stdio.h>
PROCESS(rpl_root_process,"BTL RPL root");
AUTOSTART_PROCESSES(&rpl_root_process);
static struct simple_udp_connection background;
static uint32_t bg_rx;
static void receive(struct simple_udp_connection *c,const uip_ipaddr_t *src,
  uint16_t sport,const uip_ipaddr_t *dst,uint16_t dport,const uint8_t *data,uint16_t len) {
  (void)c;(void)src;(void)sport;(void)dst;(void)dport;
  if(len==BG_BYTES && data[0]==0xB7) ++bg_rx;
}
PROCESS_THREAD(rpl_root_process,ev,data) {
  static struct etimer timer;
  static uip_ipaddr_t ip,prefix;
  static rpl_dag_t *dag;
  PROCESS_BEGIN();
  if(node_id!=1 || !network_init()) PROCESS_EXIT();
  node_address(&ip,1);dag=rpl_set_root(RPL_DEFAULT_INSTANCE,&ip);
  if(!dag) {printf("BTL,FATAL,ROOT\n");PROCESS_EXIT();}
  node_address(&prefix,0);rpl_set_prefix(dag,&prefix,64);
  if(!simple_udp_register(&background,BG_PORT,NULL,BG_PORT,receive)) {
    printf("BTL,FATAL,UDP,1\n");PROCESS_EXIT();
  }
  printf("BTL,ROOT,1,fd00::/64\n");
  printf("#A Role=RPL ROOT\n");
  etimer_set(&timer,10*CLOCK_SECOND);
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
    printf("BTL,NET,1,1,%u,0,%lu\n",dag->rank,(unsigned long)bg_rx);
    etimer_reset(&timer);
  }
  PROCESS_END();
}
