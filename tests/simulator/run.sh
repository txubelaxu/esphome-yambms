#!/bin/sh
# [Etxea] Builds a simulator configuration and runs it with the clock that does not wait (fast_clock.c).
#
#   sh tests/simulator/run.sh                       the charge rotation, 14 days : tests/simulator/rotation.yaml
#   sh tests/simulator/run.sh simulator             the scenarios of YamBMS_LP_Simulator.yaml, about 2 hours
#   sh tests/simulator/run.sh simulator 1 2 3       the same, three times : each seed is another possible run
#   sh tests/simulator/run.sh empty_voltage         the same scenarios, with BMSs that have a voltage of an empty cell
#
# From the root of the repository, on Linux, with esphome and cc. Nothing is opened to the network: the API
# of the simulator is left out. Logs and results stay in tests/simulator/out/.
set -e
cd "$(dirname "$0")/../.."
what=${1:-rotation}
[ $# -gt 0 ] && shift
[ $# -eq 0 ] && set -- 1
out=tests/simulator/out
mkdir -p "$out"
cc -O2 -shared -fPIC -o "$out/fast_clock.so" tests/simulator/fast_clock.c

case "$what" in
  rotation) yaml=tests/simulator/rotation.yaml; check="python3 -I tests/simulator/rotation_check.py" ;;
  simulator) yaml=tests/simulator/simulator.yaml; check="python3 -I tools/simulator_check.py" ;;
  empty_voltage) yaml=tests/simulator/empty_voltage.yaml; check="python3 -I tools/simulator_check.py" ;;
  *) echo "rotation, simulator or empty_voltage" >&2; exit 2 ;;
esac
esphome compile "$yaml" > "$out/$what.build.log" 2>&1 || { tail -30 "$out/$what.build.log"; exit 1; }
program=tests/simulator/.esphome/build/yambms-simulator/.pioenvs/yambms-simulator/program

failed=0
for seed in "$@"; do
  home="$out/home-$what-$seed"        # a first start each time : nothing saved from the run before
  rm -rf "$home"; mkdir -p "$home"
  began=$(date +%s)
  HOME="$PWD/$home" LD_PRELOAD="$PWD/$out/fast_clock.so" FAST_CLOCK_START=1800000000 FAST_CLOCK_SEED="$seed" \
    "$program" > "$out/$what-$seed.log" 2>&1
  echo "== $what, seed $seed: $(( $(date +%s) - began )) s"
  $check "$out/$what-$seed.log" > "$out/$what-$seed.txt" 2>&1 || true
  # Some lines of tools/simulator_check.py are different in this fork, and that is wanted: it keeps the
  # discharge off until the voltage is yambms_dvl_hysteresis_v above the discharge voltage. So the DCL does
  # not come and go there (F1, a defect that the script expects), and the inverter is at the discharge
  # voltage for so little that the trace, one line every 5 s, can miss it. With a voltage of an empty cell
  # in the BMS, the SoC of a low cell does not come and go either (#365, expected by the script too), and
  # the discharge stops by that cell before the bank is at the discharge voltage.
  bad=$(grep "FAIL" "$out/$what-$seed.txt" | grep -v -e "F1 DCL toggling: absent" -e "Discharge voltage reached" -e "#365 SoC flips near UVP: absent" -e "== Result" || true)
  if [ -n "$bad" ] || ! grep -q "== Result" "$out/$what-$seed.txt"; then
    failed=1; echo "$bad"; tail -1 "$out/$what-$seed.txt"
  else
    echo "ok, $(grep -c PASS "$out/$what-$seed.txt") checks"
  fi
  rm -rf "$home"
done
exit $failed
