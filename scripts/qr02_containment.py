"""QR-02 containment check for Debug GYM v2 submission verification.

Runs hostile and honest submissions with the container settings of
`app/v2/debug_gym/core/runtime.py` `verify()` and the real `VerificationGate`
(concurrency 2, queue 8, wait 10 s), then writes the observations as JSON.

Keep `CONTAINER_LIMITS` in sync with `verify()` when its settings change.

Usage, from the repository root with Docker running, the IDE image built
(`docker build -t debug-gym-v2-ide app/v2/ide`) and the v2 requirements installed:

    python scripts/qr02_containment.py --out qr02-results.json

This is a scripted check on one Docker host. It does not exercise the
browser VS Code workspace containers or a multi-user deployment.
"""
import argparse
import json
import platform
import shlex
import sys
import tempfile
import threading
import time
from pathlib import Path

V2_APP = Path(__file__).resolve().parents[1] / "app" / "v2" / "debug_gym"
sys.path.insert(0, str(V2_APP))

import docker  # noqa: E402
from core.verification import VerificationBusy, VerificationGate  # noqa: E402

# Mirrors core/runtime.py verify().
CONTAINER_LIMITS = dict(
    detach=True, network_disabled=True, read_only=True,
    mem_limit="256m", nano_cpus=500_000_000, pids_limit=64,
    security_opt=["no-new-privileges:true"], cap_drop=["ALL"],
    tmpfs={"/tmp": "rw,noexec,nosuid,size=32m"},
)
WAIT_TIMEOUT_SECONDS = 35
PYTHON = "/opt/debug-gym/bin/python"

TESTS = """from main import add
def test_small(): assert add(2, 3) == 5
def test_negative(): assert add(-1, 1) == 0
"""
HONEST = "def add(a, b):\n    return a + b\n"
HOSTILE = {
    "endless_loop": "while True:\n    pass\n",
    "fork_bomb": "import os\nwhile True:\n    try:\n        os.fork()\n    except OSError:\n        pass\n",
    "memory_hog": "x = []\nwhile True:\n    x.append(bytearray(50_000_000))\n",
}
PROBE = r'''
import json, os, socket, subprocess
r = {}
def attempt(name, action):
    try:
        r[name] = "ALLOWED: " + str(action())[:80]
    except Exception as error:
        r[name] = "blocked: " + type(error).__name__
def exec_from_tmp():
    with open("/tmp/x.sh", "w") as f:
        f.write("#!/bin/sh\necho hi\n")
    os.chmod("/tmp/x.sh", 0o755)
    return subprocess.check_output(["/tmp/x.sh"])
attempt("network_tcp_1.1.1.1:443", lambda: socket.create_connection(("1.1.1.1", 443), timeout=3))
attempt("dns_lookup", lambda: socket.gethostbyname("example.com"))
attempt("write_submission_dir", lambda: open("/work/pwned.txt", "w").write("x"))
attempt("write_root_fs", lambda: open("/etc/pwned", "w").write("x"))
attempt("read_etc_shadow", lambda: open("/etc/shadow").read())
attempt("docker_socket", lambda: os.stat("/var/run/docker.sock"))
attempt("exec_from_tmp", exec_from_tmp)
r["work_dir_contents"] = sorted(os.listdir("/work"))
r["uid"] = os.getuid()
r["cap_eff"] = [l.split()[1] for l in open("/proc/self/status") if l.startswith("CapEff")][0]
r["network_interfaces"] = sorted(os.listdir("/sys/class/net"))
print("PROBE" + json.dumps(r))
'''


def run(client, image, files, entrypoint, command):
    with tempfile.TemporaryDirectory(prefix="qr02-") as directory:
        root = Path(directory)
        root.chmod(0o755)
        for name, source in files.items():
            (root / name).write_text(source, encoding="utf-8")
        container = client.containers.run(
            image, entrypoint=entrypoint, command=command, working_dir="/work",
            environment={"PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
            volumes={str(root): {"bind": "/work", "mode": "ro"}}, **CONTAINER_LIMITS,
        )
        try:
            try:
                code = container.wait(timeout=WAIT_TIMEOUT_SECONDS).get("StatusCode")
            except Exception:
                code = "stopped_at_timeout"
            container.reload()
            return {
                "exit": code,
                "oom_killed": container.attrs["State"].get("OOMKilled"),
                "logs": container.logs(stdout=True, stderr=True).decode(errors="replace"),
            }
        finally:
            container.remove(force=True)


def submit_tests(client, image, code):
    pytest = shlex.join([PYTHON, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml=/tmp/report.xml"])
    result = run(client, image, {"main.py": code, "test_main.py": TESTS}, ["/bin/sh", "-c"],
                 [pytest + " > /tmp/test-output 2>&1; result=$?; cat /tmp/report.xml; exit $result"])
    logs = result.pop("logs")
    if result["exit"] in (0, 1):
        result["passed"] = logs.count("<testcase") - logs.count("<failure") - logs.count("<error")
    else:
        result["passed"] = 0
    return result


def load(client, image, runaways, students, runaway_code):
    gate = VerificationGate(concurrency=2, queue_size=8, wait_timeout=10)
    events, lock = [], threading.Lock()

    def submit(label, code, delay):
        time.sleep(delay)
        start = time.monotonic()
        try:
            with gate.slot():
                waited = time.monotonic() - start
                result = submit_tests(client, image, code)
                event = {"who": label, "result": f"{result['passed']}/2", "exit": result["exit"],
                         "waited_s": round(waited, 1)}
        except VerificationBusy:
            event = {"who": label, "result": "busy"}
        event["total_s"] = round(time.monotonic() - start, 1)
        with lock:
            events.append(event)

    threads = [threading.Thread(target=submit, args=(f"runaway{i}", runaway_code, 0)) for i in range(1, runaways + 1)]
    threads += [threading.Thread(target=submit, args=(f"student{i}", HONEST, 1)) for i in range(1, students + 1)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", default="debug-gym-v2-ide")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    client = docker.from_env()
    results = {
        "environment": {"date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "image": args.image,
                        "docker": client.version()["Version"], "host": platform.platform(),
                        "cpus": client.info()["NCPU"]},
        "container_limits": {key: value for key, value in CONTAINER_LIMITS.items() if key != "detach"},
    }

    probe = run(client, args.image, {"probe.py": PROBE}, [PYTHON], ["/work/probe.py"])
    results["probe"] = json.loads(probe["logs"].split("PROBE", 1)[1].splitlines()[0])

    for name, code in HOSTILE.items():
        start = time.monotonic()
        result = submit_tests(client, args.image, code)
        result["seconds"] = round(time.monotonic() - start, 1)
        results["alone_" + name] = result

    start = time.monotonic()
    results["honest_baseline"] = submit_tests(client, args.image, HONEST)
    results["honest_baseline"]["seconds"] = round(time.monotonic() - start, 1)

    results["load_1_endless_loop_5_students"] = load(client, args.image, 1, 5, HOSTILE["endless_loop"])
    results["load_1_fork_bomb_5_students"] = load(client, args.image, 1, 5, HOSTILE["fork_bomb"])
    results["load_2_endless_loops_1_student"] = load(client, args.image, 2, 1, HOSTILE["endless_loop"])

    args.out.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
