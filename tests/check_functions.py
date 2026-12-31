#!/usr/bin/env python3
"""Each function of the JK-PB can be switched off, alone or all of them (committed files only).

Usage: python3 -I tests/check_functions.py   (needs esphome in the PATH)
"""
import concurrent.futures as cf, os, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Something that is only in the final configuration when the function is there
MARKS = {
    "function_connections": "battery_resistance:",
    "function_watch": "overcurrent_time_left:",
    "function_incidents": "last_incident:",
    "function_panel": "jk_rs485_web:",
    "function_overcurrent_relief": "limit_discharge",
    "function_charge_rotation": "Charge Rotation Status",
}


def main():
    if subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True).stdout.strip():
        print("WARNING: there are changes that are not committed, and this test does not see them")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        source = subprocess.run(["git", "-C", ROOT, "archive", "HEAD"], check=True, capture_output=True).stdout
        repo = tmp / "repo"
        repo.mkdir()
        subprocess.run(["tar", "-x", "-C", repo], input=source, check=True)
        git = ["git", "-C", repo, "-c", "user.name=test", "-c", "user.email=test@localhost"]
        for args in (["init", "-q", "-b", "main"], ["add", "-Af", "."], ["commit", "-qm", "test"]):
            subprocess.run([*git, *args], check=True)
        n = int(os.environ.get("GIT_CONFIG_COUNT", 0))
        env = dict(os.environ, GIT_CONFIG_COUNT=str(n + 1))
        env[f"GIT_CONFIG_KEY_{n}"] = f"url.file://{repo}.insteadOf"
        env[f"GIT_CONFIG_VALUE_{n}"] = "https://github.com/txubelaxu/esphome-yambms"
        text = (repo / "YamBMS_JK-PB_x2_Victron.yaml").read_text()

        def run(case):
            name, values = case
            yaml = text
            for package in ("standard", "minimal"):  # the functions also go with the smaller packages
                if name.endswith(f"{package} package"):
                    yaml, count = re.subn(r"bms_combine_JK_RS485_Modbus_bms_full\.yaml", f"bms_combine_JK_RS485_Modbus_bms_{package}.yaml", yaml)
                    assert count >= 1, package
            for key, value in values.items():
                line = f"  {key}: {value}\n" if value is not None else ""
                yaml, count = re.subn(rf"^  {key}: .*\n", line, yaml, flags=re.M)
                assert count == 1, key
            folder = tmp / re.sub(r"\W+", "_", name)
            folder.mkdir()
            (folder / "secrets.yaml").write_text("wifi_ssid: test\nwifi_password: test-value\ndomain: .local\n")
            (folder / "test.yaml").write_text(yaml)
            result = subprocess.run(["esphome", "config", "test.yaml"], cwd=folder, env=env, capture_output=True, text=True)
            return name, values, result.returncode, result.stdout, result.stderr

        yes, no = dict.fromkeys(MARKS, "'yes'"), dict.fromkeys(MARKS, "'no'")
        cases = [("all", yes), ("none", no), ("without quotes", dict.fromkeys(MARKS, "no")), ("a typing error", {**yes, "function_watch": "'yess'"}),
                 ("not written", dict.fromkeys(MARKS)),
                 ("all, standard package", yes), ("none, standard package", no), ("all, minimal package", yes), ("none, minimal package", no)]
        cases += [(f"without {key}", {**yes, key: "'no'"}) for key in MARKS] + [(f"only {key}", {**no, key: "'yes'"}) for key in MARKS]
        run(("first", yes))  # downloads the packages and the component once
        failures = 0
        with cf.ThreadPoolExecutor(max_workers=6) as pool:
            for name, values, code, out, err in pool.map(run, cases):
                if name == "a typing error":
                    ok = code != 0 and "function_watch" in out + err
                else:
                    expected = {k: "yes" in (values[k] or "") for k in MARKS}  # without the line, off
                    found = {k: mark in out for k, mark in MARKS.items()}
                    ok = code == 0 and found == expected
                print(f"{'ok     ' if ok else 'FAILED '} {name}")
                if not ok:
                    failures += 1
                    print((out + err)[-1500:])
        return failures > 0


sys.exit(main())
