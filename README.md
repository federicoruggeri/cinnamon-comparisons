# cinnamon-comparisons

Experiments comparing [cinnamon](https://github.com/nlp-unibo/cinnamon) with other
Python configuration frameworks, for the cinnamon software paper.

## Setup

```bash
uv sync
```

`uv.lock` pins every framework version, and `results/errors.json` records the
versions that produced each result and where cinnamon was installed from.
The benchmark requires cinnamon 3.1.1 or later: earlier releases stop resolution
when a dependency variant fails Pydantic validation (E6), instead of rejecting the
combination. `uv.lock` pins the 3.1.2 release from PyPI.

## Error-detection benchmark

```bash
uv run python run_errors.py
```

One small pipeline (a data loader, a model and a task, in `common/components.py`)
is configured in seven ways, one directory per implementation under `frameworks/`.
Every case runs in two setups:

- plain: each implementation configures the shared components, which validate
  nothing;
- declared: each implementation configures the subclasses in
  `common/declared.py`, whose signatures annotate the ranges with Pydantic types
  and whose constructors validate the ranges and the `heads_divide_hidden`
  condition through a Pydantic model. The harness swaps `common.components` for
  `common.declared` in a copy of each implementation, so every library receives
  the declarations of the cinnamon configurations.

The benchmark injects six configuration errors (`errors.py`), each written as the
edit a user would make to that implementation's configuration source. Every case
runs in a fresh copy of the directory and a fresh process, and the harness records
the first stage that does not complete:

- `load`: the configuration is parsed and resolved, and no component is constructed;
- `build`: the components are constructed;
- `run`: the task runs;
- `not detected`: the run completes with the wrong configuration.

Results are written to `results/errors.json` (with the decisive error lines of
each case, machine-local paths replaced by placeholders) and `results/errors.md`.

### Rules that keep the comparison fair

1. The shared components are identical for every framework, import no framework
   and validate nothing. Each implementation may only add a configuration layer.
2. In the plain setup, each implementation declares every check its framework
   supports in that layer:
   types and ranges in cinnamon `Param`s, a cross-parameter condition in cinnamon,
   dataclass schemas in `hydra_structured`, and Pydantic-typed signatures in the
   confection registered functions.
3. Frameworks that read types from the component signature (jsonargparse, Fiddle)
   see only the plain `int` and `float` hints of the shared components. Range
   checks there would require framework types inside the component.
4. E6 needs a sweep, so it applies only to the implementations that exercise
   one: cinnamon variants and Hydra multirun. Fiddle sweeps are not exercised.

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
