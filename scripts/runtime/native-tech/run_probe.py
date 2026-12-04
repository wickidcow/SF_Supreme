#!/usr/bin/env python3
"""Native published v83 + Supreme 1.0.22 actual generator fixture; disposable world only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

CORE = "1be90c31dd69f42c3508e81b5575d38c57cdc12a9aa03923cf4d6774d1dc5f73"
ADDON = "43d43853e3884eb19b41e07bf3a32107a57aed5f3f618c2984c67b01c059b80b"
CORE_SOURCE = "07999236e2a66a55fb4fb510c869afc3f19194b4"
ADDON_SOURCE = "88f423b1e4df9673b4be46d4f71401b76257fcbf"
RUNTIMES = {
    "paper-1.21.11-132": "5ffef465eeeb5f2a3c23a24419d97c51afd7dbb4923ff42df9a3f58bba1ccfba",
    "paper-26.2-129": "b1d8f6bfa1b6101fa8e947b53041cb3bdf5540e7b83b6547ca19ba7edefeb083",
    "paper-26.3-145": "64bc3219f7ee2a23ad79690c911bfc35767b2ce7383c78aa191980f7e383426a",
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def boot(root, java, phase):
    proof = root / "plugins/SupremeNativeTechProbe"
    marker = "SUPREME_NATIVE_TECH_" + phase.upper() + "_PASS"
    log_path = root / ("console-" + phase + ".log")
    with log_path.open("w") as log:
        process = subprocess.Popen(
            [str(java), "-Xms256M", "-Xmx1536M", "-Dterminal.jline=false",
             "-Dterminal.ansi=false", "-DcentralRepository=https://repo.maven.apache.org/maven2/",
             "-Dsupreme.native.probe=disposable", "-Dsupreme.native.phase=" + phase,
             "-jar", "server.jar", "--nogui"], cwd=root, stdin=subprocess.PIPE,
            stdout=log, stderr=subprocess.STDOUT, text=True)
        try:
            deadline = time.monotonic() + 330
            while time.monotonic() < deadline:
                require(process.poll() is None, "native server exited: " + phase)
                failure = proof / (phase + ".fail")
                require(not failure.exists(), failure.read_text() if failure.exists() else "")
                if (proof / (phase + ".pass")).exists():
                    break
                time.sleep(0.5)
            else:
                raise TimeoutError("native fixture timed out: " + phase)
            process.stdin.write("stop\n")
            process.stdin.flush()
            process.wait(timeout=100)
            require(process.returncode == 0, "server did not stop cleanly")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=20)
    content = log_path.read_text(errors="replace")
    require(content.count(marker) == 1 and "SUPREME_NATIVE_TECH_FAIL" not in content,
            "missing unique native marker: " + phase)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("core", "addon", "server", "work"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--runtime", choices=RUNTIMES, required=True)
    args = p.parse_args()
    core, addon, server = (x.resolve() for x in (args.core, args.addon, args.server))
    require(sha(core) == CORE and core.stat().st_size == 8930873, "published v83 mismatch")
    require(sha(addon) == ADDON and addon.stat().st_size == 488789, "published Supreme mismatch")
    require(sha(server) == RUNTIMES[args.runtime], "native Paper mismatch")
    root = args.work.resolve()
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(server, root / "server.jar")
    java_home = Path(os.environ["JAVA_HOME"])
    java = java_home / "bin/java"
    with (root / "bootstrap.log").open("w") as log:
        subprocess.run([str(java), "-jar", "server.jar", "--version"], cwd=root,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=240)
    libraries = sorted((root / "libraries").rglob("*.jar"))
    require(bool(libraries), "Paper bootstrap libraries missing")
    source = Path(__file__).with_name("SupremeNativeTechProbe.java")
    classes = root / "probe-classes"
    classes.mkdir()
    subprocess.run([str(java_home / "bin/javac"), "--release", "21",
                    "-cp", os.pathsep.join(map(str, [core, addon, *libraries])),
                    "-d", str(classes), str(source)], check=True, timeout=180)
    (classes / "plugin.yml").write_text(
        "name: SupremeNativeTechProbe\nmain: audit.SupremeNativeTechProbe\n"
        "version: '1'\napi-version: '1.21.11'\ndepend: [Slimefun, Supreme]\n")
    plugins = root / "plugins"
    plugins.mkdir()
    subprocess.run([str(java_home / "bin/jar"), "cf", str(plugins / "SupremeNativeTechProbe.jar"),
                    "-C", str(classes), "."], check=True)
    shutil.copyfile(core, plugins / "Slimefun.jar")
    shutil.copyfile(addon, plugins / "Supreme.jar")
    # Use the original config except two explicit fixture-only production parameters.
    with zipfile.ZipFile(addon) as archive:
        config = archive.read("config.yml").decode()
    for before, after in (("  base-time-tech-generator: 1800", "  base-time-tech-generator: 3"),
                          ("  tech-generator-max-amount: 64", "  tech-generator-max-amount: 5")):
        require(config.count(before) == 1, "fixture config anchor changed")
        config = config.replace(before, after)
    (plugins / "Supreme").mkdir()
    (plugins / "Supreme/config.yml").write_text(config)
    (root / "eula.txt").write_text("eula=true\n")
    (root / "server.properties").write_text(
        "online-mode=false\nserver-ip=127.0.0.1\nserver-port=0\n"
        "level-name=disposable-supreme-native\nlevel-type=minecraft:flat\n"
        "generate-structures=false\nview-distance=2\nsimulation-distance=2\n"
        "spawn-protection=0\nmax-players=1\npause-when-empty-seconds=-1\n")
    (root / "bukkit.yml").write_text("settings:\n  allow-end: false\n")
    for phase in ("seed", "verify"):
        boot(root, java, phase)
        require(sha(plugins / "Slimefun.jar") == CORE and sha(plugins / "Supreme.jar") == ADDON
                and sha(root / "server.jar") == RUNTIMES[args.runtime], "staged binaries changed")
    proof = plugins / "SupremeNativeTechProbe"
    capture = proof / "actual-carbonado.bin"
    require(capture.is_file() and capture.stat().st_size > 0, "actual output capture absent")
    result = {
        "schema": 1, "case": "supreme_tech_generator_actual_output_restart",
        "runtime": args.runtime, "core_source": CORE_SOURCE, "core_sha256": CORE,
        "addon_source": ADDON_SOURCE, "addon_sha256": ADDON, "server_sha256": RUNTIMES[args.runtime],
        "probe_sha256": sha(source), "runner_sha256": sha(Path(__file__)),
        "item_id": "CARBONADO", "actual_output_sha256": sha(capture),
        "actual_output_size": capture.stat().st_size, "fresh_quantity": 5,
        "distinct_fixture_quantity": 3, "phases": ["seed", "verify"],
        "fixture_config": {"base_time": 3, "max_amount": 5},
        "scope": "actual registered card/tick, native output slot, inventory merge, clean restart; no live historical item or full producer coverage",
    }
    (root / "native-tech-evidence.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
