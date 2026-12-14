#!/bin/bash
# Build and test the core 0 headphone routine (Beta 5). Run in WSL with the XMOS tools.
# The test compares with NI's own crossfade function. Its bytes are read from your own core 0 image of firmware 42
# (TILE0, default ../../tools/analysis/tile0.bin, not part of this repository).
set -eo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TOOLS="${XMOS_TOOLS:-$HOME/xmos/XMOS/xTIMEcomposer/Community_14.4.1}"
cd "$TOOLS" && source SetEnv >/dev/null && cd "$HERE"
export LD_LIBRARY_PATH="$HOME/xmos/compat:$LD_LIBRARY_PATH"
W="$(mktemp -d)"
# NI's crossfade function (fn_1617e, 0xa6 bytes, position independent) from the local image, for the test only
python3 - "$W/ni.S" <<'PY'
import sys, os
t = open(os.environ.get("TILE0", "../../tools/analysis/tile0.bin"), "rb").read()[0x617e:0x6224]
assert t[:2] == bytes.fromhex("4777") and t[-2:] == bytes.fromhex("c777")
open(sys.argv[1], "w").write(".text\n.globl ni_xfade\n.align 2\nni_xfade:\n" + "".join(".byte 0x%02x\n" % b for b in t))
PY
xcc -Os -target=XK-1A -Wall sim_cue.c sim_glue.S "$W/ni.S" -o "$W/sim.xe"
timeout 120 xsim "$W/sim.xe"
for v in "42 0x1a308 0x1617e 0x1743a" "51 0x1a334 0x161aa 0x17466"; do
  set -- $v
  xcc -c -DCAVE=$2 -DXF=$3 -DCALL=$4 prod.S -o "$W/prod_$1.o"
  xobjdump -d "$W/prod_$1.o" > "prod_$1.dis"
  xobjcopy -O binary "$W/prod_$1.o" "$W/prod_$1.bin" 2>/dev/null || true
  cp "$W/prod_$1.o" "prod_$1.o"
done
rm -rf "$W"
