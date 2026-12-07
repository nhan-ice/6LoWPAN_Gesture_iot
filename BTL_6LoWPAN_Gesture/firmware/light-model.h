#ifndef BTL_LIGHT_MODEL_H
#define BTL_LIGHT_MODEL_H
#include <stdint.h>
#define WIRE_VERSION 1
#define REQUEST_LEN 8
#define RESPONSE_LEN 9
enum { OP_OFF=1, OP_ON, OP_UP, OP_DOWN, OP_MODE, OP_TOGGLE };
enum { APPLY_OK=0, APPLY_DUPLICATE=1, APPLY_INVALID=2, APPLY_STALE=3 };
typedef struct { uint8_t on, brightness, mode; } light_state_t;
typedef struct {
  light_state_t state;
  uint16_t last_seq;
  uint8_t has_last, last_request[REQUEST_LEN];
} light_model_t;
uint16_t wire_u16(const uint8_t *p);
void wire_put_u16(uint8_t *p, uint16_t x);
void light_init(light_model_t *m);
/* Displayed number 1..6 -> existing CoAP op; invalid number -> 0. */
uint8_t light_op_for_number(uint8_t number);
uint8_t light_apply(light_model_t *m, const uint8_t *p, unsigned len);
#endif
