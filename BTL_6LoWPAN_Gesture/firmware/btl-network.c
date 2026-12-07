#include "btl-network.h"
#include <stdio.h>
void node_address(uip_ipaddr_t *ip,uint16_t id) {
  uip_ip6addr(ip,0xfd00,0,0,0,0,0,0,id);
}
int network_init(void) {
  uip_ipaddr_t ip;
  if(node_id<1 || node_id>8) {
    printf("BTL,FATAL,NODE_ID,%u\n",node_id);return 0;
  }
  node_address(&ip,node_id);
  if(!uip_ds6_addr_add(&ip,0,ADDR_MANUAL)) {
    printf("BTL,FATAL,ADDR,%u\n",node_id);return 0;
  }
  uip_ds6_if.cur_hop_limit=INITIAL_HOP_LIMIT;
  printf("BTL,BOOT,%u,fd00::%x\n",node_id,node_id);
  return 1;
}
