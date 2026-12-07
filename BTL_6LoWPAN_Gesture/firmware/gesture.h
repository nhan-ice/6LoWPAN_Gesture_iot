#ifndef BTL_GESTURE_H
#define BTL_GESTURE_H
#include <stdint.h>
#define SAMPLE_COUNT 64
#define FINGERS_PER_HAND 5
#define FINGER_COUNT 10
#define SAMPLE_PERIOD_MS 50
#define FINGER_CLOSED_MAX 30
#define FINGER_OPEN_MIN 70
/* Normalized extension 0..100: right hand then left hand;
 * within each hand: thumb, index, middle, ring, little.
 * Synthetic finger-sensor signals; NOT camera pixels or an image classifier. */
typedef struct { uint8_t extension[FINGER_COUNT]; } sample_t;
/* Gesture IDs are the displayed numbers. They are NOT wire operation IDs. */
enum { G_UNKNOWN=0, G_ONE, G_TWO, G_THREE, G_FOUR, G_FIVE, G_SIX };
enum { REJECT_NONE=0, REJECT_INPUT, REJECT_START,
       REJECT_COUNT, REJECT_CHANGE, REJECT_RELEASE,
       REJECT_SHORT, REJECT_HANDS, REJECT_LONG, REJECT_IDLE };
typedef struct {
  uint8_t fingers, held_samples, start_index, end_index;
  uint8_t right_fingers, left_fingers;
  uint8_t released, reject_reason;
  uint16_t hold_ms;
} features_t;
/* Raw simulated samples and their period only; no truth label.
 * UNKNOWN unless exactly one complete, released pose is in the window. */
uint8_t gesture_classify(const sample_t *samples, uint32_t sample_period_us,
                        features_t *features);
void gesture_generate(uint8_t truth, uint16_t trial, uint16_t seed,
                      uint16_t noise, sample_t *samples);
#endif
