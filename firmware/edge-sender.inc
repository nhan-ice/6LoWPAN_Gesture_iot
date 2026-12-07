/* Included once per light ID by edge-camera.c. Do not add an include guard. */
#define BTL_SENDER_NAME2(n) edge_send_##n##_process
#define BTL_SENDER_NAME(n) BTL_SENDER_NAME2(n)
#define BTL_RESPONSE_NAME2(n) response_##n
#define BTL_RESPONSE_NAME(n) BTL_RESPONSE_NAME2(n)
#define BTL_PROCESS_THREAD(name,ev,data) PROCESS_THREAD(name,ev,data)

static void BTL_RESPONSE_NAME(BTL_SENDER_ID)(void *response) {
  response_for_node(BTL_SENDER_ID,response);
}

BTL_PROCESS_THREAD(BTL_SENDER_NAME(BTL_SENDER_ID),ev,data) {
  static uip_ipaddr_t destination;
  static coap_packet_t request[1];
  static uint8_t token[2];
  static char body[COMMAND_TEXT_CAP];
  static int length;
  PROCESS_BEGIN();
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(ev==PROCESS_EVENT_POLL);
    if(!active[BTL_SENDER_ID-3]) continue;
    length=command_encode(body,sizeof(body),&commands[BTL_SENDER_ID-3]);
    if(length<0) {
      printf("BTL,FATAL,ENCODE\n");
      active[BTL_SENDER_ID-3]=0;
      ++done_count;process_poll(&edge_camera_process);continue;
    }
    wire_put_u16(token,commands[BTL_SENDER_ID-3].seq);
    node_address(&destination,BTL_SENDER_ID);
    coap_init_message(request,COAP_TYPE_CON,COAP_POST,0);
    coap_set_header_uri_path(request,COMMAND_URI);
    coap_set_header_content_format(request,TEXT_PLAIN);
    coap_set_token(request,token,sizeof(token));
    coap_set_payload(request,body,length);
    printf("BTL,TX_TEXT,%u,%u,%s\n",commands[BTL_SENDER_ID-3].seq,BTL_SENDER_ID,body);
    printf("BTL,SEND,%u,%u,%u,%u,%u\n",commands[BTL_SENDER_ID-3].seq,BTL_SENDER_ID,
      commands[BTL_SENDER_ID-3].trial,commands[BTL_SENDER_ID-3].op,
      commands[BTL_SENDER_ID-3].arg);
    COAP_BLOCKING_REQUEST(&destination,UIP_HTONS(COAP_DEFAULT_PORT),request,
                          BTL_RESPONSE_NAME(BTL_SENDER_ID));
    if(!replied[BTL_SENDER_ID-3])
      printf("BTL,FAIL,%u,%u,%u\n",commands[BTL_SENDER_ID-3].seq,BTL_SENDER_ID,
        commands[BTL_SENDER_ID-3].trial);
    active[BTL_SENDER_ID-3]=0;
    ++done_count;process_poll(&edge_camera_process);
  }
  PROCESS_END();
}

#undef BTL_SENDER_NAME2
#undef BTL_SENDER_NAME
#undef BTL_RESPONSE_NAME2
#undef BTL_RESPONSE_NAME
#undef BTL_PROCESS_THREAD
