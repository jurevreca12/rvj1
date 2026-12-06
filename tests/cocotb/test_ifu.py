# Copyright 2026, Jožef Stefan Institute and University of Ljubljana, Slovenia
# Apache 2.0 License, see LICENSE file in root directory
# SPDX-License-Identifier: Apache-2.0
#

import pytest
from forastero.io import IORole, io_suffix_style
from forastero import BaseBench
from forastero.monitor import MonitorEvent
from forastero.driver import DriverEvent
from cocotb.triggers import ClockCycles, RisingEdge
from rvj1.io import IfuToDecoderIO, IfuJmpIO
from rvj1.request import IfuJmpInitiator
from rvj1.response import IfuToDecMonitor, DecoderResponder
from rvj1.sequence import ifu_jmp_to_addr, dec_backpressure_seq
from rvj1.transaction import InstrAddrResponse

class IfuTB(BaseBench):
    def __init__(self, dut):
        super().__init__(dut, clk=dut.clk_i, rst=dut.rstn_i, rst_active_high=False)
        dec_io = IfuToDecoderIO(dut, "dec", IORole.INITIATOR, io_style=io_suffix_style)
        ifu_jmp_io = IfuJmpIO(dut, "jmp", IORole.RESPONDER, io_style=io_suffix_style)
        self.register(
            "dec_mon", 
            IfuToDecMonitor(self, dec_io, self.clk, self.rst),
            sb_filter=self.filter_dec_data_on_error
        )
        self.register(
            "dec_resp_drv",
            DecoderResponder(self, dec_io, self.clk, self.rst, blocking=False),
        )
        self.register(
            "ifu_jmp_drv",
            IfuJmpInitiator(self, ifu_jmp_io, self.clk, self.rst)
        )
        self.ifu_jmp_drv.subscribe(DriverEvent.POST_DRIVE, self.jump_change_counter)
        self.dec_mon.subscribe(MonitorEvent.CAPTURE, self.push_reference)
        self.counter = 1

    def push_reference(self, monitor, event, obj) -> None:
        target_addr = int(0x8000_0000 + (self.counter * 4))
        outofbounds = 0x8000_0100
        error = (target_addr > outofbounds)
        self.scoreboard.channels["dec_mon"].push_reference(
            InstrAddrResponse(
                instr=0 if error else self.counter, 
                error=error
            )
        )
        self.counter += 1


    def jump_change_counter(self, driver, event, obj):
        self.counter = int(((obj.addr - 0x8000_0000) / 4) + 1)

        
    def filter_dec_data_on_error(self, 
                            mon: IfuToDecMonitor,
                            event: MonitorEvent, 
                            obj: InstrAddrResponse) -> InstrAddrResponse | None:
        if obj.error:
            obj.instr = 0 # blank out instruction on error signal
        return obj	

    async def initialise(self) -> None:
        """Initialise the DUT's I/O"""
        self.rst.value = 0
        for comp in self._components.values():
            comp.io.initialise(IORole.opposite(comp.io.role))

    async def reset(self, init=True, wait_during=10, wait_after=1) -> None:
        """
        Reset the DUT.

        :param init:        Initialise the DUT's I/O
        :param wait_during: Clock cycles to hold reset active for (defaults to 20)
        :param wait_after:  Clock cycles to wait after lowering reset (defaults to 1)
        """
        # Drive reset high
        self.rst.value = 0
        # Initialise I/O
        if init:
            await self.initialise()
        # Wait before dropping reset
        if wait_during > 0:
            await ClockCycles(self.clk, wait_during)
        # Drop reset
        self.rst.value = 1
        # Wait for a bit
        if wait_after > 0:
            self.info(f"Waiting for {wait_after} cycles")
            await ClockCycles(self.clk, wait_after)


@IfuTB.testcase(
    reset_wait_during=2,
    reset_wait_after=0,
    timeout=100,
    shutdown_delay=1,
    shutdown_loops=2,
    fixture="ifu_fixture"
)
async def smoke(ifu_fixture, tb: IfuTB, log):
    await ClockCycles(tb.clk, 10)


@IfuTB.testcase(
    reset_wait_during=2,
    reset_wait_after=0,
    timeout=1000,
    shutdown_delay=1,
    shutdown_loops=2,
    fixture="ifu_fixture"
)
async def linear_run(ifu_fixture, tb: IfuTB, log):
    log.info("Scheduling random backpressure on the decoder interface.")
    tb.schedule(dec_backpressure_seq(dec=tb.dec_resp_drv), blocking=False)
    log.info("Using the jump interface to set the IFU (boot) address.")
    tb.schedule(ifu_jmp_to_addr(ifu_jmp_drv=tb.ifu_jmp_drv, addr=0x8000_0000))
    await ClockCycles(tb.clk, 100)

@IfuTB.testcase(
    reset_wait_during=2,
    reset_wait_after=0,
    timeout=1000,
    shutdown_delay=1,
    shutdown_loops=2,
    fixture="ifu_fixture"
)
async def run_and_jump(ifu_fixture, tb: IfuTB, log):
    log.info("Scheduling random backpressure on the decoder interface.")
    tb.schedule(dec_backpressure_seq(dec=tb.dec_resp_drv), blocking=False)
    log.info("Using the jump interface to set the IFU (boot) address.")
    tb.schedule(ifu_jmp_to_addr(ifu_jmp_drv=tb.ifu_jmp_drv, addr=0x8000_0000))
    await ClockCycles(tb.clk, 50)
    tb.schedule(ifu_jmp_to_addr(ifu_jmp_drv=tb.ifu_jmp_drv, addr=0x8000_006c))
    await ClockCycles(tb.clk, 100)


@IfuTB.testcase(
    reset_wait_during=2,
    reset_wait_after=0,
    timeout=1000,
    shutdown_delay=0,
    shutdown_loops=0,
    fixture="ifu_fixture"
)
async def response_error(ifu_fixture, tb: IfuTB, log):
    log.info("Scheduling random backpressure on the decoder interface.")
    tb.schedule(dec_backpressure_seq(dec=tb.dec_resp_drv), blocking=False)
    log.info("Using the jump interface to set the IFU (boot) address.")
    tb.schedule(ifu_jmp_to_addr(ifu_jmp_drv=tb.ifu_jmp_drv, addr=0x8000_0000))
    await RisingEdge(tb.dec_error_o)
    await RisingEdge(tb.dec_ready_i)
    await ClockCycles(tb.clk, 10)

