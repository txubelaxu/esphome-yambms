#!/usr/bin/env python3
"""Validates every board, every example and every package for Modbus server nodes, with the packages of this commit.

Usage: tests/check_all.py [text]     only the ones with that text in the name (committed files only)
"""
import concurrent.futures as cf
import os, pathlib, queue, re, shutil, subprocess, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
URL = "https://github.com/txubelaxu/esphome-yambms"
WORKERS = min(8, os.cpu_count() or 2)

# Old configuration, it needs the packages of its own version
SKIP = {"YamBMS_Etxea_CANDIDATE_v1.7.1.yaml"}
# Only the common part of the LED-38 and LED-48 boards
BASE_BOARDS = {"board_ESP32-S3_DevKitC-1_PVbrain2.yaml"}
# Not valid yet: shown, but they are not a failure
KNOWN = {
    "board_ESP32-P4_Elecrow-CrowPanel-Advanced-7-10.yaml": "ESPHome asks for the d1_pin of its WiFi chip",
}
# Boards that need a choice of the user: their four LEDs have other names
BOARD_VARS = {
    "board_ESP32-S3_LilyGo-T-Connect-Pro-Lite.yaml": {"board_status_led_id": "esp_light_1", "global_status_led": "esp_light_1", "network_status_led_id": "esp_light_2"},
}

HEAD = """
logger:
  level: INFO
api:
ota:
  - platform: esphome
"""


def sh(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def settings(root):
    """The settings of the DEMO configuration, for the examples that have none"""
    text = (root / "YamBMS_LP_DEMO.yaml").read_text()
    return re.search(r"^substitutions:\n(?:[ #].*\n|\n)+", text, re.M)[0]


def include(name, path, variables=None):
    text = f"  {name}: !include\n    file: {path}\n"
    if variables:
        text += "    vars:\n" + "".join(f"      {k}: '{v}'\n" for k, v in variables.items())
    return text


def entries(text):
    """The packages of an example, local (`name: !include` + file) or remote (`- path:`), as (file, vars text)"""
    found = []
    for block in re.split(r"\n(?=  \w+: !include| *- path:)", text):
        file = re.search(r"^ *(?:- path|file): *['\"]?(packages/[^'\"\s]+)", block, re.M)
        if not file or re.match(r"\s*#", block[: file.start()].rsplit("\n", 1)[-1] + block[file.start():]):
            continue
        variables = re.findall(r"^ +(\w+): *(.*)$", block.split("vars:", 1)[1], re.M) if re.search(r"^ *vars:", block, re.M) else []
        found.append((file[1], variables))
    return found


def server_nodes(path, root, head):
    """The BMSs of an example, or each one of its shunts, on a Modbus server node: without YamBMS"""
    parts = entries(path.read_text())
    if all("/shunt/" in file for file, _ in parts):
        return {k: v for i, part in enumerate(parts, 1) for k, v in server_node(f"{path.stem} ({i})", [part], root, head).items()}
    return server_node(path.stem, parts, root, head)


def server_node(title, parts, root, head):
    group, ids, found = [], set(), False
    for file, variables in parts:
        name = re.sub(r"((?:bms|shunt)_)combine_", r"\1modbus_", file)
        name = next((n for n in (name, name.replace("_full.", "_bms_full."), name.replace(".yaml", "_full.yaml")) if (root / n).exists()), name)
        if (root / name).exists() and name != file:
            values = {k: v.split("#")[0].strip() for k, v in variables}
            key = ("bms" if "/bms/" in file else "shunt", values.get("bms_id") or values.get("shunt_id"))
            if key in ids:
                continue
            ids.add(key)
            file, found = name, True
        elif "/bms/" not in file or "_options_" in file or any(k == "bms_id" for k, _ in variables):
            continue
        group.append((file, variables))
    if not found:
        return {}
    used = " ".join(v for _, variables in group for _, v in variables)
    uart = "uart_esp_3" if "uart_esp_2" in used else "uart_esp_2" if "uart_esp_1" in used else "uart_esp_1"
    link = [("modbus_role", "server"), ("modbus_uart_id", uart), ("modbus_id", "9")]
    group.insert(0, ("packages/board/board_options_itf_modbus.yaml", link))
    group[1:] = [(f, v + [("modbus_id", "9")] if re.search(r"_modbus_(?!.*(controller|sniffer))", f) else v) for f, v in group[1:]]
    return {f"{title} on a server node": text_of(group, re.sub(r"\n  yambms_\w+: *[^|\n]*(?=\n)", "", head))}


def text_of(group, head, base=""):
    text = head + "packages:\n" + include("board", "packages/board/board_ESP32-S3_Generic.yaml") + base
    for i, (file, variables) in enumerate(group):
        text += f"  p{i}: !include\n    file: {file}\n" + ("    vars:\n" + "".join(f"      {k}: {v}\n" for k, v in variables) if variables else "")
    return text


def example(path, head):
    """One or more configurations with the packages of an example, which is only a piece of a configuration"""
    base = "" if "modbus_server" in path.name else include("yambms", "packages/yambms/yambms.yaml")
    groups, seen = [[]], set()
    if "Charging_Logic" in path.name:  # an option, for the BMSs of another example
        groups[0] = entries(path.with_name("RP_BMS_example_JK_BLE.yaml").read_text())
    for file, variables in entries(path.read_text()):
        values = {k: re.sub(r"\s+#.*", "", v) for k, v in variables}
        kind = "shunt" if "/shunt/" in file else "balancer" if "/balancer/" in file else "options" if "_options_" in file else "bms"
        ids = values.get("bms_id") if kind != "shunt" else values.get("shunt_id")
        # The same id again is an alternative ("use this one, or this one"): a new configuration
        key = (kind, ids, file if kind == "options" else "")
        if ids and key in seen:
            groups.append([]); seen.clear()
        seen.add(key)
        groups[-1].append((file, variables))
    result = {}
    for n, group in enumerate(groups, 1):
        text = text_of(group, head, base)
        result[f"{path.relative_to(path.parents[2])}" + (f" ({n})" if len(groups) > 1 else "")] = text
    return result


def configurations(root):
    """name -> text of the configuration"""
    jobs, head = {}, HEAD + settings(root)
    for f in sorted(root.glob("YamBMS_*.yaml")):
        if f.name not in SKIP:
            jobs[f.name] = f.read_text()
    server = "YamBMS_Remote_Packages_modbus_server_example.yaml"
    mark = "with the `bms_modbus_*` / `shunt_modbus_*` packages.\n"
    assert mark in jobs[server]
    jobs[server] = jobs[server].replace(mark, mark + '''
      - path: packages/bms/bms_modbus_JK_UART_4G-GPS_full.yaml
        vars: { bms_id: "1", bms_name: BMS 1, bms_uart_id: uart_esp_2, bms_cell_max_cycles: "6000.0" }
''', 1)
    for f in sorted((root / "packages/board").glob("board_*.yaml")):
        if not f.name.startswith("board_options_") and f.name not in BASE_BOARDS:
            jobs[f.name] = "logger:\n" + settings(root) + "packages:\n" + include("board", f"packages/board/{f.name}", BOARD_VARS.get(f.name))
    for f in sorted((root / "examples").glob("*/*.yaml")):
        jobs.update(example(f, head))
        if f.name.startswith("LP_") and f.parent.name == "single-node":
            jobs.update(server_nodes(f, root, head))
    # Every package for server nodes, except the ones that simulate a BMS inside of YamBMS
    done = "\n".join(jobs.values())
    for f in [*(root / "packages/bms").glob("bms_modbus_*"), *(root / "packages/shunt").glob("shunt_modbus_*")]:
        if f.name not in done and "FAKE" not in f.name and not f.name.endswith("_modbus_server.yaml"):
            print("no example uses", f.name)
    return jobs


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO, capture_output=True, text=True).stdout.strip():
        print("WARNING: there are changes that are not committed, and this test does not see them")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        first = tmp / "w0"
        first.mkdir()
        subprocess.run(f"git archive HEAD | tar -x -C '{first}'", shell=True, cwd=REPO, check=True)
        # An example that still took its packages from another repository would be validated against that one
        other = [f"{f.relative_to(first)}: {u}" for f in first.rglob("*.yaml") if f.name not in SKIP
                 for u in re.findall(r"^ *url: *['\"]?(https://github\.com/[^'\"\s#]*esphome-yambms[^'\"\s#]*)", f.read_text(), re.M) if u.rstrip("/").removesuffix(".git") != URL]
        assert not other, "packages of another repository:\n" + "\n".join(other)
        names = set(re.findall(r"!secret (\w+)", "\n".join(f.read_text() for f in first.rglob("*.yaml"))))
        special = {"domain": ".local", "_static_ip": "192.0.2.10", "_gateway": "192.0.2.1", "_subnet": "255.255.255.0"}
        (first / "secrets.yaml").write_text("".join(f"{n}: {next((v for k, v in special.items() if n.endswith(k)), 'test-value')}\n" for n in sorted(names)))
        # What the examples download from GitHub comes from a copy of this commit
        pkg = tmp / "pkg"
        sh("git", "init", "-q", "-b", "main", str(pkg))
        shutil.copytree(first / "packages", pkg / "packages")
        sh("git", "add", "-f", ".", cwd=pkg)
        sh("git", "-c", "user.name=test", "-c", "user.email=test@localhost", "commit", "-qm", "test", cwd=pkg)
        for ref in set(re.findall(r"^ *ref: *['\"]?([^'\"\s#]+)", (first / "YamBMS_Etxea_v1.8.2.yaml").read_text(), re.M)) - {"main"}:
            sh("git", "tag", ref, cwd=pkg)
        n = int(os.environ.get("GIT_CONFIG_COUNT", 0))
        env = dict(os.environ, GIT_CONFIG_COUNT=str(n + 1), **{f"GIT_CONFIG_KEY_{n}": f"url.file://{pkg}.insteadOf", f"GIT_CONFIG_VALUE_{n}": URL})
        jobs = {k: v for k, v in configurations(first).items() if only in k}
        folders = queue.Queue()  # one folder per worker: ESPHome downloads the components inside
        for i in range(WORKERS):
            if i:
                shutil.copytree(first, tmp / f"w{i}")
            folders.put(tmp / f"w{i}")

        def run(name):
            folder = folders.get()
            try:
                (folder / "check.yaml").write_text(jobs[name])
                out = subprocess.run(["esphome", "config", "check.yaml"], cwd=folder, env=env, capture_output=True, text=True)
                log = out.stdout + out.stderr
                bad = out.returncode != 0 or "Configuration is valid!" not in log
                missing = sorted(set(re.findall(r"could not resolve all the variables: '(\w+)'", log)) | set(re.findall(r"\bid\(\w*\$\{(\w+)\}", log)))
                notes = sorted(set(re.findall(r"WARNING .*(?:deprecated|[Rr]emoved in).*", log)))
                return name, bad, missing, notes, log
            finally:
                folders.put(folder)

        failed = known = 0
        with cf.ThreadPoolExecutor(WORKERS) as pool:
            for name, bad, missing, notes, log in pool.map(run, jobs):
                bad = bad or bool(missing)
                if bad and name in KNOWN:
                    print("known  ", name, "-", KNOWN[name], flush=True)
                    known += 1
                    continue
                failed += bad
                print("FAILED " if bad else "ok     ", name, f"  variables without a value: {', '.join(missing)}" if missing else "", flush=True)
                for note in notes:
                    print("          ", note[:200])
                if bad:
                    text = log[log.find("Failed config"):] if "Failed config" in log else log[-1500:]
                    lines = [x for x in text.splitlines() if "looks like an expression" not in x and re.match(r"^\S.*\[source|^ {2,}(?!.*(?://|ESP_LOG|;$))[\['A-Z].*[.:]$|.*(rror|Couldn't find|is undefined)", x)]
                    print("\n".join("          " + x.strip()[:220] for x in lines[:8]))
        print(f"{len(jobs) - failed - known} of {len(jobs)} are valid")
        return 1 if failed or not jobs else 0


sys.exit(main())
