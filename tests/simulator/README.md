# The simulator, without the wait

YamBMS has a simulator: `YamBMS_LP_Simulator.yaml` is YamBMS itself, built as a program for the computer, with simulated batteries and a simulated inverter ([how it works](../../documents/README/dev/DEMO_simulator_test_results.md)). It runs in real time: a Cut-Off timer of 180 s lasts 180 s, and its scenarios take about two hours.

More than 99% of that time the program sleeps until the next second. `fast_clock.c` gives it a clock of its own: a sleep returns at once, and the clock of the program moves forward by the time it asked for. The program sees the same seconds in the same order. The code of YamBMS and of the simulator is not changed.

| | In real time | With `fast_clock.c` |
|---|---|---|
| The scenarios of the simulator | 2 hours | 2 seconds |
| 14 days of 24 hours, with the charge rotation | 14 days | 2 minutes |

## How to run it

On Linux, with `esphome` and `cc`, from the root of the repository:

```sh
sh tests/simulator/run.sh                   # the charge rotation through 14 days
sh tests/simulator/run.sh simulator         # the scenarios of the simulator
sh tests/simulator/run.sh simulator 1 2 3   # the same three times, each seed is another possible run
sh tests/simulator/run.sh empty_voltage     # the same scenarios, with BMSs that have a voltage of an empty cell
```

Logs and results stay in `tests/simulator/out/`. No port is opened: the API of the simulator is left out.

## The same run again, or another one

ESPHome starts each `interval` at a random moment of its period, so two runs of the simulator are never the same: in the deep discharge, the charge current that YamBMS asks for ends between 231 A and 249 A from one run to another. With `FAST_CLOCK_SEED` those random numbers come from the seed: the same seed gives the same log, byte for byte, and another seed gives another possible run. A result that holds with 30 seeds does not depend on that chance.

## What is tested with it

- **The charge rotation** (`rotation.yaml`, `rotation_check.py`): 14 days of 24 hours with nothing shortened. A full charge at the first start, with its 30 minutes of absorption; normal charges that stop at 95%; a full charge by itself 10 days later; and one asked with `Full Charge Now`.
- **The scenarios of YamBMS** (`simulator.yaml`, `tools/simulator_check.py`) with the code of this fork.

- **The same scenarios with a voltage of an empty cell in each BMS** (`empty_voltage.yaml`), as a JK has with its `SOC-0% Volt.`. With it this fork does not correct the SoC of a low cell by itself, and stops the discharge by the lowest cell: in 30 runs the SoC of the weak pack never came and went between 0% and its value (5 times in each run without that setting, YamBMS issue 365), with no undervoltage cut-off. The simulated BMS does not put its own SoC at 0% there, as a JK does.

Two lines of `tools/simulator_check.py` are different here, and `run.sh` accepts them: this fork keeps the discharge off until the voltage is `yambms_dvl_hysteresis_v` above the discharge voltage. So the DCL does not come and go there (`F1`, a defect that the script expects to find), and `Discharge voltage reached` can fail, as the inverter is at that voltage for less than the 5 s between two lines of the trace.

## How it was checked

- The same program, in real time and with the fast clock. The charge rotation, 22 minutes: the same status and mode in all the lines, and every change at the same second. The scenarios of the simulator, its two hours: `tools/simulator_check.py` gives the same result line by line, and 1450 of the 1464 lines of the trace have the same scenario and status. The other 14 are one line each, at a change of status: the two runs did not have the same random start.
- `rotation_check.py` fails when the rotation is broken on purpose.

## Limits

- Only Linux, and only programs of the ESPHome `host` platform with one thread.
- The program must talk to nobody: what is on the other side of a socket lives in real time.
- The batteries are the simulated ones (`DEMO`). The functions of this fork that read a JK BMS are not here: they have their own tests in `tests/core_host/`.
