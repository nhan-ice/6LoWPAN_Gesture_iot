#include "gesture.h"
#include "light-model.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void cmd(uint8_t *p,uint16_t seq,uint8_t op,uint8_t arg) {
  memset(p,0,REQUEST_LEN); p[0]=1;p[1]=op;wire_put_u16(p+2,seq);p[6]=arg;
}
static void pose(sample_t *s,unsigned mask,unsigned start,unsigned length) {
  unsigned i,j;
  memset(s,0,SAMPLE_COUNT*sizeof(*s));
  for(i=start;i<start+length && i<SAMPLE_COUNT;i++)
    for(j=0;j<FINGER_COUNT;j++) s[i].extension[j]=(mask&(1U<<j)) ? 100 : 0;
}
int main(int argc,char **argv) {
  sample_t s[SAMPLE_COUNT]; features_t f;
  unsigned trial,truth,pred,correct=0;
  uint16_t noise=argc>1 ? (uint16_t)atoi(argv[1]) : 10;
  unsigned matrix[7][7]={{0}};
  light_model_t m,old; uint8_t p[REQUEST_LEN];
  for(trial=0;trial<600;trial++) {
    truth=1+trial%6;gesture_generate(truth,trial,6001,noise,s);
    pred=gesture_classify(s,50000,&f);matrix[truth][pred]++;correct+=truth==pred;
  }
  printf("HOST_ONLY,noise=%u,n=600,correct=%u,accuracy=%.4f\n",noise,correct,correct/600.0);
  for(truth=1;truth<=6;truth++) {
    printf("CM,%u",truth);for(pred=0;pred<=6;pred++)printf(",%u",matrix[truth][pred]);puts("");
  }
  /* Independent hand poses: right thumb,index,middle,ring,little then left. */
  {
    static const unsigned masks[6]={2,6,14,30,31,31|(2U<<5)};
    static const unsigned lengths[6]={6,18,19,29,30,48};
    static const uint8_t expected_ops[6]={OP_ON,OP_OFF,OP_UP,OP_DOWN,OP_MODE,OP_TOGGLE};
    unsigned g,k,hand,mask;
    for(g=1;g<=6;g++) {
      assert(light_op_for_number(g)==expected_ops[g-1]);
      for(hand=0;hand<2;hand++) {
        mask=masks[g-1];
        if(hand) mask=((mask&31U)<<5)|(mask>>5);
        for(k=0;k<6;k++) {
          pose(s,mask,4,lengths[k]);
          assert(gesture_classify(s,50000,&f)==g);
          assert(f.fingers==g && f.hold_ms==lengths[k]*50 && f.released==1);
          assert(f.right_fingers+f.left_fingers==g);
        }
      }
    }
    assert(light_op_for_number(0)==0 && light_op_for_number(7)==0);
    assert(light_op_for_number(255)==0);
  }
  {
    unsigned mask,bits,n,accepted=0;
    for(mask=0;mask<1024;mask++) {
      n=0;for(bits=mask;bits;bits>>=1)n+=bits&1;
      pose(s,mask,4,12);
      assert(gesture_classify(s,50000,&f)==(n>=1 && n<=6 ? n : G_UNKNOWN));
      if(n>=1 && n<=6) accepted++;
    }
    assert(accepted==847);
    puts("FLEXIBLE_MASKS_PASS: all 1024 masks; 847 accepted combinations for totals 1..6");
  }
  pose(s,0,0,0);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_IDLE);
  pose(s,2,4,5);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_SHORT);
  pose(s,2,4,49);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_LONG);
  /* Same symbol at 600, 950, 1450, 1800 ms is the same command. */
  pose(s,6,4,36);assert(gesture_classify(s,50000,&f)==G_TWO);
  pose(s,21,4,12);assert(gesture_classify(s,50000,&f)==G_THREE);
  pose(s,21U<<5,4,12);assert(gesture_classify(s,50000,&f)==G_THREE);
  pose(s,14U|(14U<<5),4,12);assert(gesture_classify(s,50000,&f)==G_SIX); /* 3+3 */
  pose(s,30U|(6U<<5),4,12);assert(gesture_classify(s,50000,&f)==G_SIX); /* 4+2 */
  pose(s,2U|(2U<<5),4,12);assert(gesture_classify(s,50000,&f)==G_TWO); /* 1+1 */
  pose(s,31U|(6U<<5),4,12);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_COUNT); /* 7 fingers */
  pose(s,1023,4,12);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_COUNT); /* 10 fingers */
  pose(s,2,0,12);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_START);
  pose(s,2,4,60);assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_RELEASE);
  pose(s,2,4,12);s[9].extension[1]=0;
  assert(gesture_classify(s,50000,&f)==G_ONE); /* one-frame dropout */
  pose(s,2,4,12);s[8].extension[8]=100;
  assert(gesture_classify(s,50000,&f)==G_ONE); /* other-hand spike */
  pose(s,2,4,12);s[7].extension[1]=50;s[8].extension[1]=50;
  assert(gesture_classify(s,50000,&f)==G_ONE); /* hysteresis */
  pose(s,2,4,12);s[10].extension[2]=100;s[11].extension[2]=100;
  assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_CHANGE);
  pose(s,2,4,12);s[10].extension[1]=0;s[11].extension[1]=0;
  s[10].extension[6]=100;s[11].extension[6]=100;
  assert(gesture_classify(s,50000,&f)==G_ONE); /* total unchanged across hands */
  pose(s,2,4,12);s[30].extension[1]=100;s[31].extension[1]=100;
  assert(gesture_classify(s,50000,&f)==G_UNKNOWN); /* second pose */
  memset(s,50,sizeof(s));assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(f.reject_reason==REJECT_INPUT);
  pose(s,2,4,12);s[9].extension[9]=101;
  assert(gesture_classify(s,50000,&f)==G_UNKNOWN);
  assert(gesture_classify(NULL,50000,&f)==G_UNKNOWN);
  assert(gesture_classify(s,0,&f)==G_UNKNOWN);
  assert(gesture_classify(s,100001,&f)==G_UNKNOWN);
  assert(gesture_classify(s,50000,NULL)==G_UNKNOWN);
  pose(s,2,4,18);assert(gesture_classify(s,60000,&f)==G_ONE);
  assert(f.hold_ms==1080 && f.reject_reason==REJECT_NONE);
  if(noise<=10) assert(correct==600);
  light_init(&m);assert(m.state.on==0 && m.state.brightness==70);
  cmd(p,1,OP_ON,0);assert(light_apply(&m,p,8)==APPLY_OK && m.state.on==1);
  cmd(p,2,OP_UP,70);assert(light_apply(&m,p,8)==APPLY_OK && m.state.brightness==100);
  assert(light_apply(&m,p,8)==APPLY_DUPLICATE && m.state.brightness==100);
  cmd(p,3,OP_DOWN,100);assert(light_apply(&m,p,8)==APPLY_OK && m.state.brightness==0);
  cmd(p,4,OP_TOGGLE,0);assert(light_apply(&m,p,8)==APPLY_OK && m.state.on==0);
  assert(light_apply(&m,p,8)==APPLY_DUPLICATE && m.state.on==0);
  old=m;p[1]=OP_ON;assert(light_apply(&m,p,8)==APPLY_INVALID);
  assert(memcmp(&old,&m,sizeof(m))==0);
  cmd(p,1,OP_ON,0);assert(light_apply(&m,p,8)==APPLY_STALE);
  cmd(p,5,OP_MODE,0);assert(light_apply(&m,p,8)==APPLY_OK && m.state.mode==1);
  cmd(p,6,OP_MODE,0);assert(light_apply(&m,p,8)==APPLY_OK && m.state.mode==2);
  cmd(p,7,OP_MODE,0);assert(light_apply(&m,p,8)==APPLY_OK && m.state.mode==0);
  old=m;cmd(p,8,OP_DOWN,101);assert(light_apply(&m,p,8)==APPLY_INVALID);
  assert(light_apply(&m,p,7)==APPLY_INVALID && memcmp(&old,&m,sizeof(m))==0);
  puts("CORE_ASSERTIONS_PASS (not a Cooja network test)");return 0;
}
