#ifndef BTL_COMMAND_PROTOCOL_H
#define BTL_COMMAND_PROTOCOL_H
#include <stddef.h>
#include "light-model.h"
#define COMMAND_URI "light/cmd"
#define COMMAND_TEXT_CAP 64
#define ACK_TEXT_CAP 64
typedef struct {
  uint16_t seq, trial;
  uint8_t op, arg;
} command_t;
typedef struct {
  uint16_t seq;
  uint8_t node, op, status;
  light_state_t state;
} command_ack_t;
const char *command_name(uint8_t op);
int command_encode(char *out, size_t cap, const command_t *cmd);
int command_decode(const uint8_t *data, size_t len, command_t *cmd);
int command_ack_encode(char *out, size_t cap, const command_ack_t *ack);
int command_ack_decode(const uint8_t *data, size_t len, command_ack_t *ack);
int command_ack_matches(const command_ack_t *ack, const command_t *cmd,
                        uint8_t target);
/* Internal adapter to the existing lamp model; these 8 bytes are NOT sent. */
uint8_t command_apply(light_model_t *lamp, const command_t *cmd);
#endif
