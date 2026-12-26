# reproducible-build check: gcc -> stage0 -> stage1 -> stage2 vs published sha256
set -e
cd ~/ftlcbench/toolchain/repo; source ~/usegcc16.sh; export FTLC_JOBS=16
flags="-std=c++23 -O3 -Wall -Wextra -Wno-unused-parameter"
[ -x build/stage0 ] || g++ -std=c++23 -O0 -w -Isrc -Ibuild/gen src/unity.cpp -o build/stage0
echo stage0 ok
build/stage0 $flags -Isrc -Ibuild/gen src/unity.cpp -static -o build/stage1 >/dev/null 2>&1; echo stage1 ok
top=$PWD; mkdir -p build/rtmemo; n=0
for f in src/tools/train/*.c src/tools/train/*.cpp; do for o in -O0 -O3; do n=$((n+1)); mkdir -p build/rtmemo/$n
 (cd build/rtmemo && FTLC_RTMEMO_RECORD="$PWD/$n" FTLC_NOCACHE=1 "$top/build/stage1" $o "$top/$f" -o /dev/null); done; done
build/mkembed --rtmemo build/rtmemo build/gen
memo=-DFTLC_RTMEMO_IMAGE=$(sha256sum build/gen/rtmemo.inc | cut -c1-64)
build/stage1 $flags $memo -Isrc -Ibuild/gen src/unity.cpp -static -o build/stage2
sha256sum build/stage2 ../ftlc; echo BOOTDONE
