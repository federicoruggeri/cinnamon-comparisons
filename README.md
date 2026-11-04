# cinnamon-comparisons

Experiments comparing [cinnamon](https://github.com/nlp-unibo/cinnamon) with other
Python configuration frameworks, for the cinnamon software paper.

## Setup

```bash
uv sync
```

`uv.lock` pins every framework version, and `results/errors.json` records the
versions and the cinnamon commit that produced each result. cinnamon is pinned to
an unreleased commit of `main` that contains strict configuration validation
(nlp-unibo/cinnamon#74), until the 3.0.0 release.

## Error-detection benchmark

```bash
uv run python run_errors.py
```

One small pipeline (a data loader, a model and a task, in `common/components.py`)
is configured in seven ways, one directory per implementation under `frameworks/`.
The benchmark injects six configuration errors (`errors.py`), each written as the
edit a user would make to that implementation's configuration source. Every case
runs in a fresh copy of the directory and a fresh process, and the harness records
the first stage that does not complete:

- `load`: the configuration is parsed and resolved, and no component is constructed;
- `build`: the components are constructed;
- `run`: the task runs;
- `not detected`: the run completes with the wrong configuration.

Results are written to `results/errors.json` (with the decisive error line of each
case) and `results/errors.md`.

### Rules that keep the comparison fair

1. The shared components are identical for every framework, import no framework
   and validate nothing. Each implementation may only add a configuration layer.
2. Each implementation declares every check its framework supports in that layer:
   types and ranges in cinnamon `Param`s, a cross-parameter condition in cinnamon,
   dataclass schemas in `hydra_structured`, and Pydantic-typed signatures in the
   confection registered functions.
3. Frameworks that read types from the component signature (jsonargparse, Fiddle)
   see only the plain `int` and `float` hints of the shared components. Range
   checks there would require framework types inside the component.
4. E6 needs a built-in sweep, so it applies only to cinnamon variants and Hydra
   multirun.

### Known limits

- The pipeline is small and synthetic, and the errors are chosen by the cinnamon
  author. The error list should be reviewed for errors that favour other
  frameworks.
- confection 1.3.4 accepts the declared Pydantic ranges but does not enforce them;
  see the docstring of `frameworks/confection/registered.py`.

## Feature comparison

`features.md` compares the frameworks feature by feature, with a source for every
cell.

## Smoke test

`./smoke.sh <framework>` runs one implementation unmodified.
