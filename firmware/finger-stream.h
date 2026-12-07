#ifndef BTL_FINGER_STREAM_H
#define BTL_FINGER_STREAM_H
#include <stdint.h>
#define FINGER_STABLE_MS 250UL
#define FINGER_RELEASE_MS 200UL
/* A slow i686 VM can take longer than one camera frame between inferences. */
#define FINGER_GAP_MS 1300UL
typedef struct {
  uint8_t present, right, left, target, step;
  uint32_t frame;
} finger_frame_t;
typedef struct {
  uint8_t candidate, candidate_target, candidate_step;
  uint8_t last, last_target, last_step, have_time, releasing;
  uint32_t since, release_since, last_time;
  /* First frame of the current stable candidate, valid when candidate != 0. */
  uint32_t candidate_frame;
} finger_gate_t;
uint8_t finger_total(uint8_t right,uint8_t left);
int finger_frame_parse(const char *line,finger_frame_t *out);
void finger_gate_init(finger_gate_t *g);
/* Total 1..6 only, no finger identity or per-hand split constraints. */
uint8_t finger_gate_update(finger_gate_t *g,const finger_frame_t *f,
                          uint32_t now_ms,uint8_t enabled);
#endif
