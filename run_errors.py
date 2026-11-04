"""Inject every error into every framework and record where it is caught.

    python run_errors.py

Each case runs in a fresh copy of the framework's directory and a fresh process.
The child writes a marker after each stage: `loaded` (configuration parsed and
resolved, no component constructed), `built` (components constructed) and `ran`.
cinnamon also writes `rejected` when resolution excludes a configuration and
states why. The first stage without its marker is where the error was caught.
"""

import importlib.metadata
import json
import platform
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from errors import ERRORS, MUTATIONS

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def run_case(framework: str, mutation) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / framework
        shutil.copytree(ROOT / "frameworks" / framework, work)
        for file, old, new in mutation:
            text = (work / file).read_text()
            assert text.count(old) == 1, f"{framework}: {old!r} not unique in {file}"
            (work / file).write_text(text.replace(old, new))
        events = work / "events.jsonl"
        env = {**os.environ, "EVENTS": str(events), "PYTHONPATH": f"{ROOT}:{work}"}
        proc = subprocess.run(
            [sys.executable, "child.py"], cwd=work, env=env,
            capture_output=True, text=True, timeout=120,
        )
        marks = [json.loads(line) for line in events.read_text().splitlines()] if events.exists() else []
    names = [m["event"] for m in marks]
    ran = names.count("ran")
    if "rejected" in names:
        stage = "load"
    elif proc.returncode == 0:
        stage = "not detected"
    elif names.count("built") > ran:
        stage = "run"
    elif names.count("loaded") > names.count("built"):
        stage = "build"
    else:
        stage = "load"
    noise = ("HYDRA_FULL_ERROR", "errors.pydantic.dev", "^")
    lines = [line.strip() for line in (proc.stderr or "").splitlines() if line.strip()]
    tail = [line for line in lines if not any(n in line for n in noise)][-3:]
    reasons = [m["reason"] for m in marks if m["event"] == "rejected"]
    return {"stage": stage, "runs_completed": ran, "rejected": reasons, "stderr_tail": tail}


PACKAGES = ("cinnamon-core", "hydra-core", "omegaconf", "gin-config", "fiddle",
            "jsonargparse", "confection", "catalogue", "pydantic")


def environment() -> dict:
    """Versions that produced the results; a git install also records its commit."""
    versions = {name: importlib.metadata.version(name) for name in PACKAGES}
    direct = importlib.metadata.distribution("cinnamon-core").read_text("direct_url.json")
    commit = json.loads(direct).get("vcs_info", {}).get("commit_id") if direct else None
    return {"python": platform.python_version(), "packages": versions, "cinnamon_commit": commit}


def main() -> None:
    results = {}
    for framework, cases in MUTATIONS.items():
        baseline = run_case(framework, [])
        assert baseline["stage"] == "not detected", (framework, baseline)
        results[framework] = {
            error: (run_case(framework, cases[error]) if cases[error] is not None else None)
            for error in ERRORS
        }
        print(framework, {e: (r or {}).get("stage", "n.a.") for e, r in results[framework].items()})
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "errors.json").write_text(
        json.dumps({"environment": environment(), "results": results}, indent=2) + "\n"
    )

    header = "| Framework | " + " | ".join(ERRORS) + " |"
    lines = [header, "|" + "---|" * (len(ERRORS) + 1)]
    for framework, row in results.items():
        cells = []
        for error, r in row.items():
            if r is None:
                cells.append("n.a.")
            elif error == "E6" and r["stage"] != "load":
                cells.append(f"{r['stage']}, {r['runs_completed']} runs completed")
            else:
                cells.append(r["stage"])
        lines.append(f"| {framework} | " + " | ".join(cells) + " |")
    legend = "\n".join(f"- {e}: {d}" for e, d in ERRORS.items())
    (RESULTS / "errors.md").write_text(
        "# Where each injected error is caught\n\n" + "\n".join(lines) + "\n\n" + legend + "\n"
    )


if __name__ == "__main__":
    main()
