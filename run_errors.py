"""Inject every error into every implementation and record where it is caught.

    python run_errors.py

Every case runs in two setups. In the plain setup each implementation configures
the shared components of `common/components.py`, which validate nothing. In the
declared setup each implementation configures the subclasses of
`common/declared.py`, which declare and validate the ranges and the condition of
the cinnamon configurations, so every library receives the same declarations.

Each case runs in a fresh copy of the implementation directory and a fresh
process. The child writes a marker after each stage: `loaded` (configuration
parsed and resolved, no component constructed), `built` (components constructed)
and `ran`. cinnamon also writes `rejected` when resolution excludes a
configuration, with the reason. The first stage without its marker is the stage
that caught the error: `load`, `construction`, or `run`.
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
SETUPS = ("plain", "declared")
# The declared setup swaps the shared components for their declared subclasses.
DECLARED = (
    ("from common import components", "from common import declared as components"),
    ("common.components", "common.declared"),
)
SOURCE_SUFFIXES = {".py", ".yaml", ".gin", ".cfg"}


def declare(text: str) -> str:
    for old, new in DECLARED:
        text = text.replace(old, new)
    return text


def scrub(line: str, work: Path) -> str:
    """Drop machine-local paths from a diagnostic line."""
    for path, placeholder in ((work, "<work>"), (ROOT, "<repository>"), (Path.home(), "<home>")):
        line = line.replace(str(path), placeholder)
    return line


def run_case(library: str, mutation, setup: str = "plain") -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / library
        shutil.copytree(ROOT / "libraries" / library, work)
        if setup == "declared":
            for path in work.rglob("*"):
                if path.suffix in SOURCE_SUFFIXES:
                    path.write_text(declare(path.read_text()))
            mutation = [(file, declare(old), declare(new)) for file, old, new in mutation]
        for file, old, new in mutation:
            text = (work / file).read_text()
            assert text.count(old) == 1, f"{library}: {old!r} not unique in {file}"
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
        stage = "construction"
    else:
        stage = "load"
    noise = ("HYDRA_FULL_ERROR", "errors.pydantic.dev", "^")
    lines = [line.strip() for line in (proc.stderr or "").splitlines() if line.strip()]
    tail = [scrub(line, work) for line in lines if not any(n in line for n in noise)][-3:]
    reasons = [m["reason"] for m in marks if m["event"] == "rejected"]
    return {"stage": stage, "runs_completed": ran, "rejected": reasons, "stderr_tail": tail}


PACKAGES = ("cinnamon-core", "hydra-core", "omegaconf", "gin-config", "fiddle",
            "jsonargparse", "confection", "catalogue", "pydantic")


def environment() -> dict:
    """Versions that produced the results, and where cinnamon was installed from.

    A git install records its commit. A local build records no path, so the
    results carry no machine-local information.
    """
    versions = {name: importlib.metadata.version(name) for name in PACKAGES}
    direct = importlib.metadata.distribution("cinnamon-core").read_text("direct_url.json")
    if not direct:
        source = "PyPI"
    else:
        info = json.loads(direct)
        commit = info.get("vcs_info", {}).get("commit_id")
        source = f"git {info['url']}@{commit}" if commit else "local build"
    return {"python": platform.python_version(), "packages": versions, "cinnamon_source": source}


def table(results: dict) -> list[str]:
    lines = ["| Library | " + " | ".join(ERRORS) + " |", "|" + "---|" * (len(ERRORS) + 1)]
    for library, row in results.items():
        cells = []
        for error, r in row.items():
            if r is None:
                cells.append("n.a.")
            elif error == "E6":
                runs = r["runs_completed"]
                cells.append(f"{r['stage']}, {runs} run{'s' if runs != 1 else ''} completed")
            else:
                cells.append(r["stage"])
        lines.append(f"| {library} | " + " | ".join(cells) + " |")
    return lines


def main() -> None:
    results = {}
    for setup in SETUPS:
        results[setup] = {}
        for library, cases in MUTATIONS.items():
            baseline = run_case(library, [], setup)
            assert baseline["stage"] == "not detected", (setup, library, baseline)
            results[setup][library] = {
                error: (run_case(library, cases[error], setup) if cases[error] is not None else None)
                for error in ERRORS
            }
            stages = {e: (r or {}).get("stage", "n.a.") for e, r in results[setup][library].items()}
            print(setup, library, stages)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "errors.json").write_text(
        json.dumps({"environment": environment(), "results": results}, indent=2) + "\n"
    )

    sections = [f"## {setup.capitalize()} setup\n\n" + "\n".join(table(results[setup])) for setup in SETUPS]
    legend = "\n".join(f"- {e}: {d}" for e, d in ERRORS.items())
    (RESULTS / "errors.md").write_text(
        "# Where each injected error is caught\n\n" + "\n\n".join(sections) + "\n\n" + legend + "\n"
    )


if __name__ == "__main__":
    main()
