#ifndef BTL_NETWORK_H
#define BTL_NETWORK_H
#include "contiki.h"
#include "contiki-net.h"
#include "sys/node-id.h"
#define INITIAL_HOP_LIMIT 64
#define BG_PORT 8765
#define BG_BYTES 64
void node_address(uip_ipaddr_t *ip,uint16_t id);
int network_init(void);
#endif
