cd ~/ftlcbench/bench; P=/usr/bin/python3
taskset -c 8 $P driver.py time 3 1 > time_j1.tsv 2> time.err
$P driver.py time 5 128 > time_j128.tsv 2>> time.err
for r in 1 2 3; do for c in gcc ftlc; do taskset -c 8 $P driver.py run $c r$r; done; done > run.log 2>&1
echo ALLDONE >> run.log
