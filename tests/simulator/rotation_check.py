#!/usr/bin/env python3
"""Checks the log of tests/simulator/rotation.yaml: the charge rotation through 14 simulated days."""
import re, sys

rows, pressed, done = [], None, False
line_re = re.compile(r"\[rot_trace[^\]]*\]: t=\s*(\d+) \| (\S*)\s*\| (\S*)\s*\| (.*?)\s*\| soc=\s*(\S+) target=\s*(\S+) days=\s*(\S+) \| b1=\s*(\S+) b2=\s*(\S+) b3=\s*(\S+) \|")
for line in open(sys.argv[1], errors="replace"):
    m = line_re.search(line)
    if m and m[4]:          # the first minute has no status yet
        rows.append(dict(t=int(m[1]), status=m[2], mode=m[3], rotation=m[4], soc=float(m[5]), target=float(m[6]), days=float(m[7]),
                         bms=[float(m[8]), float(m[9]), float(m[10])]))
    elif "Full Charge Now pressed" in line and rows:
        pressed = rows[-1]["t"]
    elif "Sequence done" in line:
        done = True
DAY = 86400
fails = 0


def check(name, ok, detail=""):
    global fails
    print("PASS" if ok else "FAIL", "", name, f"({detail})" if detail else "")
    fails += not ok


def when(t):
    return f"day {t // DAY + 1} {t % DAY // 3600:02d}:{t % 3600 // 60:02d}"   # hours since sunrise


check("the run reached its end: 14 days", done and rows and rows[-1]["t"] >= 14 * DAY - 120, when(rows[-1]["t"]) if rows else "no lines")
check("Full Charge Now was pressed on day 13", pressed is not None and pressed // DAY == 12, when(pressed) if pressed else "")
if not rows or pressed is None:
    sys.exit(1)

# The full charges : each stretch of lines with "Full charge"
full, start = [], None
for before, r in zip([None] + rows, rows):
    if r["rotation"] == "Full charge" and start is None:
        start = r["t"]
    elif r["rotation"] != "Full charge" and start is not None:
        full.append((start, before["t"])); start = None
check("three full charges, and each one ends", len(full) == 3 and start is None, ", ".join(f"{when(a)} to {when(b)}" for a, b in full))
check("nothing else than Normal: up to 95% between them", {r["rotation"] for r in rows} == {"Full charge", "Normal: up to 95%"}, str(sorted({r["rotation"] for r in rows})))
if len(full) != 3:
    sys.exit(1)

for name, (a, b) in zip(("first start", "by itself", "asked with the button"), full):
    part = [r for r in rows if a <= r["t"] <= b]
    after = next(r for r in rows if r["t"] > b)
    absorbed = sum(1 for r in part if r["status"] == "Cut-Off")
    tops = [max(r["bms"][i] for r in part) for i in range(3)]
    check(f"full charge {name}: 100% as target, every BMS to 99% or more", all(r["target"] == 100 for r in part) and min(tops) >= 99, f"{tops}")
    check(f"full charge {name}: the 30 minutes of absorption are done", 29 <= absorbed <= 40, f"{absorbed} min in Cut-Off")
    check(f"full charge {name}: then Normal, 95% as target and 10 days to the next", after["target"] == 95 and after["days"] == 10 and after["mode"] == "AUTO",
          f"{after['target']:.0f}%, {after['days']:.0f} days, {after['mode']}")
check("the first one starts with the program: no full charge was known", full[0][0] <= 120, when(full[0][0]))
gap = (full[1][1] - full[0][1]) / DAY
check("the second one comes by itself, 10 days after the first", full[1][0] < pressed and 9.5 <= gap <= 10.5, f"{gap:.2f} days from end to end")
check("the third one starts when the button is pressed", 0 <= full[2][0] - pressed <= 120, f"{full[2][0] - pressed} s after")
manual = {r["t"] for r in rows if r["mode"] != "AUTO"}
check("MAN only during the charge asked by hand, AUTO the rest of the time", bool(manual) and all(full[2][0] <= t <= full[2][1] for t in manual)
      and {r["mode"] for r in rows} == {"AUTO", "MAN"}, f"{len(manual)} min in {sorted({r['mode'] for r in rows if r['mode'] != 'AUTO'})}")

# The days with no full charge
normal = []
for d in range(14):
    part = [r for r in rows if r["t"] // DAY == d]
    if part and all(r["rotation"] != "Full charge" for r in part):
        normal.append((d + 1, max(r["soc"] for r in part), max(max(r["bms"]) for r in part), any(r["status"] == "Float" for r in part), any(r["status"] == "Cut-Off" for r in part)))
check("ten days or more with a normal charge", len(normal) >= 10, f"days {[n[0] for n in normal]}")
check("a normal charge stops at 95%", all(94 <= n[1] <= 96 for n in normal), f"highest SoC of each day {[int(n[1]) for n in normal]}")
check("a normal charge ends in Float, with no absorption", all(n[3] and not n[4] for n in normal))
check("a normal charge takes no BMS to 99%", all(n[2] < 99 for n in normal), f"highest BMS of each day {[int(n[2]) for n in normal]}")
count = [r["days"] for r in rows if full[0][1] < r["t"] < full[1][0]]
check("the days to the next full charge go down one by one, from 10 to 0", sorted(set(count), reverse=True) == [float(x) for x in range(10, -1, -1)][: len(set(count))]
      and count == sorted(count, reverse=True) and count[0] == 10 and count[-1] <= 1, f"{count[0]:.0f} to {count[-1]:.0f}")
print("== Result:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
