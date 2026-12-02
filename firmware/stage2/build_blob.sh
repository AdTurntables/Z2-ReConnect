#!/bin/bash
# Build the firmware blob (midi_glue + z2midi + hooks) and run the XS1 simulator test. Run in WSL.
# Output: blob.elf, blob.dis here. Then: cd ../../tools && python patch_stage2.py build/ni_t1.bin ../firmware/stage2/blob.elf <out_t1.bin>
set -eo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TOOLS="${XMOS_TOOLS:-$HOME/xmos/XMOS/xTIMEcomposer/Community_14.4.1}"
cd "$TOOLS" && source SetEnv >/dev/null && cd "$HERE"
export LD_LIBRARY_PATH="$HOME/xmos/compat:$LD_LIBRARY_PATH"
# Z2_FW=51 builds the blob for NI factory firmware 51 (hooks_fw51.S, blob_fw51.elf); default 42 as before
FW="${Z2_FW:-42}"; SUF=""; [ "$FW" = 42 ] || SUF="_fw$FW"
export Z2_FW="$FW"
python3 gen_hooks.py "hooks$SUF.S"
W="$(mktemp -d)"
xcc -Os -target=XK-1A -DZ2M_NO_NAMES -Wall -nostartfiles midi_glue.c "hooks$SUF.S" ../z2midi/z2midi.c -o "$W/blob.xe"
(cd "$W" && xobjdump --split blob.xe >/dev/null)
cp "$W/image_n0c0_2.elf" "blob$SUF.elf"
xobjdump -d "blob$SUF.elf" > "blob$SUF.dis"
xcc -Os -target=XK-1A -DZ2M_NO_NAMES sim_test.c ../z2midi/z2midi.c -o "$W/sim.xe" 2>&1 | grep -v -i hook || true
timeout 120 xsim "$W/sim.xe"
rm -rf "$W"
