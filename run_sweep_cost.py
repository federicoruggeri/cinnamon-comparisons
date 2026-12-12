"""Time how long each library takes to produce and validate every configuration of a sweep.

    python run_sweep_cost.py

The sweep varies the dropout of the pipeline model over N values, so every library
produces N pipeline configurations. The timed region starts after imports and ends
when every configuration is produced and validated, before any component is
constructed:

- cinnamon: `Registry.build` on a copy of `libraries/cinnamon` whose dropout
  declares N - 1 variants next to its default, which derives N task keys and
  validates their ranges and condition;
- Hydra (YAML) and Hydra (structured): one `compose` call per dropout value on the
  configuration of `libraries/hydra_*`, followed for Hydra (structured) by
  `OmegaConf.to_object`, which runs the range and condition checks of its schemas.
  This is the work each multirun job performs before construction. Launching jobs
  is excluded, so the time is a lower bound for a multirun.

Gin, Fiddle, jsonargparse, and Confection are not timed, since their
implementations run no sweep.

Every measurement runs in a fresh process, and the median of the repetitions is
reported.
"""

import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

from run_errors import environment

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SIZES = (10, 100, 1000)
REPETITIONS = 5
DEFAULT = 0.1


def dropouts(n: int) -> list[float]:
    """N distinct dropout values in [0, 1), the default first."""
    values = [round(0.9 * i / n, 6) for i in range(n)]
    values = [v for v in values if v != DEFAULT][: n - 1]
    assert len(values) == n - 1
    return [DEFAULT, *values]


CINNAMON_CHILD = """
import json, time
from pathlib import Path
from cinnamon.registry import Registry
import cinnamon.configuration  # noqa: F401
start = time.perf_counter()
valid, invalid = Registry.build(directory=Path("."))
elapsed = time.perf_counter() - start
print(json.dumps({"seconds": elapsed, "configurations": sum(k.name == "task" for k in valid)}))
"""

HYDRA_CHILD = """
import json, sys, time
from pathlib import Path
from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf
values = json.loads(sys.argv[1])
structured = Path("schema.py").exists()
if structured:
    from schema import store
    store()
with initialize_config_dir(config_dir=str(Path("conf").resolve()), version_base=None):
    start = time.perf_counter()
    configs = [compose(config_name="config", overrides=[f"model.dropout={v}"]) for v in values]
    if structured:
        for config in configs:
            OmegaConf.to_object(config)
    elapsed = time.perf_counter() - start
assert [c.model.dropout for c in configs] == values
print(json.dumps({"seconds": elapsed, "configurations": len(configs)}))
"""


def measure(library: str, n: int) -> dict:
    values = dropouts(n)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / library
        shutil.copytree(ROOT / "libraries" / library, work)
        if library == "cinnamon":
            pipeline = work / "configurations" / "pipeline.py"
            old = "Param(0.1, ge=0, lt=1)"
            text = pipeline.read_text()
            assert text.count(old) == 1
            pipeline.write_text(text.replace(old, f"Param(0.1, ge=0, lt=1, variants={values[1:]})"))
            command = [sys.executable, "-c", CINNAMON_CHILD]
        else:
            command = [sys.executable, "-c", HYDRA_CHILD, json.dumps(values)]
        env = {**os.environ, "PYTHONPATH": f"{ROOT}:{work}"}
        runs = []
        for _ in range(REPETITIONS):
            proc = subprocess.run(command, cwd=work, env=env, capture_output=True, text=True,
                                  timeout=600, check=True)
            runs.append(json.loads(proc.stdout.strip().splitlines()[-1]))
    assert all(r["configurations"] == n for r in runs), (library, n, runs)
    seconds = statistics.median(r["seconds"] for r in runs)
    return {"configurations": n, "median_seconds": seconds, "ms_per_configuration": 1000 * seconds / n}


def main() -> None:
    libraries = ("cinnamon", "hydra_yaml", "hydra_structured")
    results = {library: [measure(library, n) for n in SIZES] for library in libraries}
    record = {
        "environment": environment(),
        "repetitions": REPETITIONS,
        "results": results,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "sweep_cost.json").write_text(json.dumps(record, indent=2) + "\n")
    lines = ["| Library | " + " | ".join(f"N={n}" for n in SIZES) + " |",
             "|---|" + "---|" * len(SIZES)]
    for f, rows in results.items():
        cells = [f"{r['median_seconds'] * 1000:.0f} ms ({r['ms_per_configuration']:.2f} ms/config)" for r in rows]
        lines.append(f"| {f} | " + " | ".join(cells) + " |")
    (RESULTS / "sweep_cost.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
