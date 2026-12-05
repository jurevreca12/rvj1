.PHONY: all clean
all: output/impl_netlist.v
output/impl_netlist.v: synth.flist output
	yosys -c synth.tcl -l output/yosys.log

output:
	mkdir output

clean:
	rm -rf output synth.flist
