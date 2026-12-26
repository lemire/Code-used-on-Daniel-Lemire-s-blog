# usage: cm.sh lib compiler ; cmake build + ctest, not timed
L=$1; C=$2; S=~/ftlcbench/srcp/$L; B=~/ftlcbench/buildw/$C/$L; mkdir -p $B; source ~/usegcc16.sh >/dev/null
if [ $C = ftlc ]; then export CC=$HOME/ftlcbench/scripts/ftlc-wrap.py CXX=$HOME/ftlcbench/scripts/ftlc-wrap.py FTLC_JOBS=2; fi
case $L in
 simdjson) O="-DSIMDJSON_DEVELOPER_MODE=ON -DBUILD_SHARED_LIBS=OFF";;
 simdutf) O="-DSIMDUTF_TESTS=ON -DSIMDUTF_BENCHMARKS=ON -DBUILD_SHARED_LIBS=OFF";;
 fast_float) O="-DFASTFLOAT_TEST=ON -DFASTFLOAT_BENCHMARKS=ON";;
 ada) O="-DADA_TESTING=ON -DADA_BENCHMARKS=ON -DBUILD_SHARED_LIBS=OFF";;
 CRoaring) O="-DENABLE_ROARING_TESTS=ON -DENABLE_ROARING_MICROBENCHMARKS=ON -DBUILD_SHARED_LIBS=OFF";;
 *) O="-DBUILD_SHARED_LIBS=OFF -DBUILD_TESTING=ON";;
esac
[ $L = CRoaring ] && [ $C = ftlc ] && X=-DROARING_BUILD_C_AS_CPP=ON; cd $B; timeout 200 cmake -S $S -B . -DCMAKE_BUILD_TYPE=Release $X $O > cfg.log 2>&1; echo "$L $C cfg=$?" > status
timeout 1200 cmake --build . -j 8 -- -k > build.log 2>&1; echo "$L $C build=$?" >> status
timeout 900 ctest -j 4 --timeout 300 > test.log 2>&1; echo "$L $C test=$?" >> status
echo DONE >> status
