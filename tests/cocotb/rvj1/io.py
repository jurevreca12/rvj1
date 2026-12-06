# Copyright 2026, Jožef Stefan Institute and University of Ljubljana, Slovenia
# Apache 2.0 License, see LICENSE file in root directory
# SPDX-License-Identifier: Apache-2.0
#

from collections.abc import Callable

from cocotb.handle import HierarchyObject
from forastero.io import BaseIO, IORole


class IfuToDecoderIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=["instr", "valid", "error"],
            resp_sigs=["ready"],
            io_style=io_style,
        )

class IfuJmpIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=["addr", "addr_valid"],
            resp_sigs=[],
            io_style=io_style,
        )

class LsuIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=["ready"],
            resp_sigs=["valid", "cmd", "addr", "data", "regdest"],
            io_style=io_style,
        )


class LsuRfIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=[],
            resp_sigs=["data", "wb", "dest"],
            io_style=io_style,
        )

class LsuExcIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=[],
            resp_sigs=[
                "load_addr_misaligned", 
                "load_access_fault", 
                "store_addr_misaligned", 
                "store_access_fault",
                "addr"
            ],
            io_style=io_style,
        )
    
class IrqIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=[
                "external",
                "timer",
                "sw",
                "lcofi",
                "platform",
                "nmi"
            ],
            resp_sigs=[],
            io_style=io_style,
        )

class DebugIO(BaseIO):
    def __init__(
        self,
        dut: HierarchyObject,
        name: str | None,
        role: IORole,
        io_style: Callable[[str | None, str, IORole, IORole], str] | None = None,
    ) -> None:
        super().__init__(
            dut=dut,
            name=name,
            role=role,
            init_sigs=["dbg_req"],
            resp_sigs=[],
            io_style=io_style,
        )