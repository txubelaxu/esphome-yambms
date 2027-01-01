#!/usr/bin/env python3
"""Host tests of the YamBMS charging logic (no ESP32 needed).

Compiles the real C++ text of yambms_core.yaml against small stubs.
Usage: tests/core_host/run.py [path to packages/yambms] [--no-limits]
"""
import pathlib, re, subprocess, sys, tempfile

here = pathlib.Path(__file__).resolve().parent
pkg = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0] != "-" else here.parents[1] / "packages/yambms"
src = (pkg / "yambms_core.yaml").read_text()
subst = dict(re.findall(r"^  (yambms_\w+): '([^']*)'", src, re.M)) | {"yambms_cell_count": "16"}
if "--no-limits" not in sys.argv:  # those of the Etxea configuration
    found = dict(re.findall(r"^  (yambms_(?:(?:max|stop)_charge_cell_v|rebulk_v_max_crate)): '([^']*)'", (here.parents[1] / "YamBMS_Etxea_v1.8.2.yaml").read_text(), re.M))
    assert len(found) == 3, f"the limits of the Etxea configuration were not found: {found}"   # or the tests of the limits would be skipped in silence
    subst |= found


def part(start, end):
    text = src[src.index(start):]
    return text[: text.index(end)]


def cpp(text):
    text = text.replace("${yambms_id}", "1")
    text = re.sub(r"\$\{(\w+)\}", lambda m: subst[m[1]], text)
    return re.sub(r"id\((?:yambms1_)?(\w+)\)", r"Y::\1", text)


logic = cpp(part("// EOC => Float", "            // Publishing sensor\n            id(yambms${yambms_id}_charging_status)"))
instruction = cpp(part("            std::string charging_instruction;", "            // Publishing sensor\n            id(yambms${yambms_id}_charging_instruction)"))
cvl = cpp(part("            if (charging_instruction == \"Bulk\")\n            {", "            // Publish the sensor\n            id(yambms${yambms_id}_requested_charge_voltage)"))
discharge = cpp(part("            bool discharging_instruction = false;", "            // Publishing sensor\n            id(yambms${yambms_id}_discharging_instruction)"))
restored = re.search(r"_var_eoc\n    type: bool\n    restore_value: (\w+)", src)[1] == "true"
can = (pkg / "yambms_canbus.yaml").read_text()
frame = can[can.index("can_id: 0x351"):]
rot = (pkg / "yambms_charge_rotation.yaml").read_text()
subst |= dict(re.findall(r"^  (yambms_rotation_\w+): '([^']*)'", rot, re.M))
rotation = cpp(rot[rot.index("          // CHARGE ROTATION"):])
full_now = cpp(rot[rot.index("          // FULL CHARGE NOW"):rot.index("\nnumber:")])
soc = (pkg / "yambms_auto_soc_limit.yaml").read_text()
soc_limit = cpp(soc[soc.index("          // Check if we are in the correct step"):])
limits = cpp(frame[frame.index("uint8_t can_mesg[8];"): frame.index("ESP_LOGD")])
bms = (pkg.parent / "bms/bms_errors_bitmask_JK_RS485_Modbus.yaml").read_text()
alarms = bms[bms.index("    lambda: |-", bms.index("sensor:\n")) + len("    lambda: |-"):].split("\n  #")[0]
alarms = alarms.replace("id(bms${bms_id}_errors_bitmask).state", "jk_errors").replace("id(jk_rs485_bms${bms_id}).errors_bitmask()", "jk_bits")
# The source of the bits is chosen when the YAML is loaded: here, the component
alarms = re.sub(r"\n *\$\{ \('const std::string &hex.*?\n", "\n", alarms)
alarms = re.sub(r"\$\{ 'hex_bits' if .*? \};", "jk_bits;", alarms)
code = (here / "harness.cpp").read_text()
for name, text in (("LOGIC", logic), ("INSTRUCTION", instruction), ("DISCHARGE", discharge), ("CVL", cvl), ("LIMITS", limits), ("ALARMS", alarms), ("ROTATION", rotation), ("FULL NOW", full_now), ("SOC LIMIT", soc_limit)):
    code = code.replace(f"/*{name}*/", text)
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp)
    (out / "t.cpp").write_text(code)
    subprocess.run(["g++", "-std=gnu++20", "-O2", "-w", "-fsanitize=address,undefined", f"-DREST={int(float(subst['yambms_rebulk_v_max_crate']) > 0)}", f"-DRESTORED={int(restored)}", f"-DLIMITS={int(float(subst['yambms_stop_charge_cell_v']) > 0)}",
                    str(out / "t.cpp"), "-o", str(out / "t")], check=True)
    status = subprocess.run([str(out / "t")]).returncode
# Values sent on the CAN bus: rounded, never cut
# put16() rounds by itself, and the version numbers of the firmware are whole numbers
cut = [line for line in can.splitlines() if re.search(r"\* 10+(\.0)?\b", line) and not re.search(r"lroundf|floorf|ceilf|put16\(|firmware\[", line) and "//" not in line.split("=")[0]]
print("FAIL" if cut else "PASS", " CAN values are rounded", f"({len(cut)} lines cut decimals)" if cut else "")
sys.exit(1 if status or cut else 0)
