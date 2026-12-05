THIS_MAKEFILE_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
include $(THIS_MAKEFILE_DIR)/../common.mk

.PHONY: all riscof rvgen rvtests cocotb clean

all: riscof cocotb

riscof:
	$(MAKE) -f riscof.mk all

rvgen:
	$(MAKE) -f rvgen.mk all

rvtests:
	$(MAKE) -f riscv-tests.mk all

cocotb: rvgen rvtests
	cd $(TEST_COCOTB_DIR) && $(PYTEST) -n auto

clean:
	rm -rf $(BUILD_TEST_DIR)