CONTIKI_PROJECT = rpl-root edge-mock edge-camera light-stub traffic
all: $(CONTIKI_PROJECT)
CONTIKI ?= ../../..
CONTIKI_WITH_IPV6 = 1
CONTIKI_WITH_RPL = 1
APPS += er-coap rest-engine
PROJECT_SOURCEFILES += gesture.c gesture-data.c light-model.c command-protocol.c btl-network.c finger-stream.c
CFLAGS += -DPROJECT_CONF_H=\"project-conf.h\"
BG_PPS ?= 0
TEST_TRIALS ?= 60
DATA_SEED ?= 2026
NOISE_LEVEL ?= 10
MOCK_COMMANDS ?= 0
TRACE_SAMPLES ?= 0
CFLAGS += -DBG_PPS=$(BG_PPS) -DTEST_TRIALS=$(TEST_TRIALS)
CFLAGS += -DDATA_SEED=$(DATA_SEED) -DNOISE_LEVEL=$(NOISE_LEVEL)
CFLAGS += -DMOCK_COMMANDS=$(MOCK_COMMANDS) -DTRACE_SAMPLES=$(TRACE_SAMPLES)
# Modern host GCC: old upstream Contiki has common symbols and pointer warnings.
# These flags do not change the protocol; warnings remain visible in build logs.
MODERN_GCC ?= $(shell $(CC) -dumpversion | awk -F. '{print ($$1 >= 10) ? 1 : 0}')
ifeq ($(MODERN_GCC),1)
CFLAGS += -fcommon -Wno-error=incompatible-pointer-types -Wno-error=int-conversion -Wno-error=implicit-function-declaration
endif
ifeq ($(TARGET),cooja)
ifneq (,$(findstring x86_64,$(shell $(CC) -dumpmachine)))
CFLAGS += -mstackrealign -mincoming-stack-boundary=3
# Classic cooja_sw does not save r12-r15 across stack switches into the JVM.
# Reserve them in native mote code to preserve the x86-64 caller's context.
CFLAGS += -ffixed-r12 -ffixed-r13 -ffixed-r14 -ffixed-r15
endif
endif
CFLAGS += $(HOST_CFLAGS)
SMALL = 1
include $(CONTIKI)/Makefile.include

# Called by Cooja with LIBNAME set. Keep already-loaded role libraries/maps.
.PHONY: btl-clean-objects
btl-clean-objects:
	rm -f obj_cooja/*.o obj_cooja/*.a *.co
