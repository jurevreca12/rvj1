THIS_MAKEFILE_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
include $(THIS_MAKEFILE_DIR)/../common.mk

RVGEN_TEST_CLASSES ?= riscv_arithmetic_basic_test \
			 		  riscv_rand_instr_test \
			  		  riscv_jump_stress_test \
			   		  riscv_loop_test \
			   		  riscv_rand_jump_test
empty :=
space := $(empty) $(empty)
comma := ,
RVGEN_TEST_CLASSES_STR := $(subst $(space),$(comma),$(strip $(RVGEN_TEST_CLASSES)))

RVGEN_NUM_ITER   ?= 20
RVGEN_START_SEED ?= 42
INDICES := $(shell seq 0 $$(( $(RVGEN_NUM_ITER) - 1 )))
RVGEN_ASM_FILES := $(foreach class,$(RVGEN_TEST_CLASSES),\
  $(addprefix $(BUILD_TEST_RVGEN_DIR)/asm_test/$(class)_,\
    $(addsuffix .S,$(INDICES))))
RVGEN_ELF_FILES := $(patsubst %.S,%.elf,$(RVGEN_ASM_FILES))

RVGEN_USER_DEFINE_FILE := $(TEST_RVGEN_DIR)/user_define.h
RVGEN_USER_INIT_FILE   := $(TEST_RVGEN_DIR)/user_init.s

RVGEN_ARGS := \
	--target $(call gnu2rvgen,$(ISA)) \
	--mabi $(MABI) \
	--test $(RVGEN_TEST_CLASSES_STR) \
	--steps gen \
	--output $(BUILD_TEST_RVGEN_DIR) \
	--gen_opts '+enable_interrupt=1 +enable_timer_irq=1' \
	--start_seed $(RVGEN_START_SEED) \
	-i $(RVGEN_NUM_ITER)

RISCV_LINK_SCRIPT := $(SCRIPTS_DIR)/rvgen.ld
RISCV_GCC_ARGS    := \
	-o0 \
	-I $(TEST_RVGEN_DIR) \
	-march=$(ISA) \
	-mabi=$(MABI) \
	-static \
	-mcmodel=medany \
	-fvisibility=hidden \
	-nostdlib \
	-nostartfiles \
	-T $(RISCV_LINK_SCRIPT)

.PHONY: all
all: $(RVGEN_ELF_FILES)

$(RVGEN_ASM_FILES) &:
	$(RVGEN) $(RVGEN_ARGS)

%.elf: %.S $(RVGEN_USER_DEFINE_FILE) $(RVGEN_USER_INIT_FILE)
	$(RISCV_GCC) $(RISCV_GCC_ARGS) -o $@ $<
