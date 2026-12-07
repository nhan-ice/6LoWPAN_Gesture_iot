#ifndef BTL_PROJECT_CONF_H
#define BTL_PROJECT_CONF_H
#undef UIP_CONF_ROUTER
#define UIP_CONF_ROUTER 1
#undef UIP_CONF_TCP
#define UIP_CONF_TCP 0
/* Keep the Cooja map's persistent blue command destinations visible instead
 * of replacing them with momentary red next-hop transmission annotations. */
#undef TCPIP_CONF_ANNOTATE_TRANSMISSIONS
#define TCPIP_CONF_ANNOTATE_TRANSMISSIONS 0
#undef NETSTACK_CONF_RDC
#define NETSTACK_CONF_RDC nullrdc_driver
#undef NETSTACK_CONF_MAC
#define NETSTACK_CONF_MAC csma_driver
#undef UIP_CONF_BUFFER_SIZE
#define UIP_CONF_BUFFER_SIZE 300
#undef UIP_CONF_MAX_ROUTES
#define UIP_CONF_MAX_ROUTES 16
#undef NBR_TABLE_CONF_MAX_NEIGHBORS
#define NBR_TABLE_CONF_MAX_NEIGHBORS 16
#undef REST_MAX_CHUNK_SIZE
#define REST_MAX_CHUNK_SIZE 64
#undef COAP_MAX_OBSERVERS
#define COAP_MAX_OBSERVERS 0
#undef RF_CHANNEL
#define RF_CHANNEL 26
#undef IEEE802154_CONF_PANID
#define IEEE802154_CONF_PANID 0xABCD
/* Standard Erbium retry settings retained; do not invent a short timeout. */
#ifndef BG_PPS
#define BG_PPS 0
#endif
#ifndef TEST_TRIALS
#define TEST_TRIALS 60
#endif
#ifndef DATA_SEED
#define DATA_SEED 2026
#endif
#ifndef NOISE_LEVEL
#define NOISE_LEVEL 10
#endif
#ifndef MOCK_COMMANDS
#define MOCK_COMMANDS 0
#endif
#ifndef TRACE_SAMPLES
#define TRACE_SAMPLES 0
#endif
#ifndef WARMUP_SECONDS
#define WARMUP_SECONDS 120
#endif
#if WARMUP_SECONDS < 30
#error WARMUP_SECONDS must be at least 30
#endif
#if TEST_TRIALS > 10000 || TEST_TRIALS < 1
#error TEST_TRIALS must be 1..10000 to prevent sequence wrap
#endif
#if BG_PPS > 100 || BG_PPS < 0
#error BG_PPS must be 0..100
#endif
#if NOISE_LEVEL > 150 || NOISE_LEVEL < 0
#error NOISE_LEVEL must be 0..150
#endif
#endif
