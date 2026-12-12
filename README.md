# cinnamon-comparisons

Experiments that compare [cinnamon](https://github.com/nlp-unibo/cinnamon) with
other Python configuration libraries, for the cinnamon software paper.

## Setup

```bash
uv sync
```

`uv.lock` pins every library version, and `results/errors.json` records the
versions that produced each result and where cinnamon was installed from.
The error benchmark requires cinnamon 3.1.1 or later, since earlier releases stop
resolution when a dependency variant fails Pydantic validation (E6) instead of
rejecting the combination. The sweep benchmark requires 3.1.3, which removes a
copy of the dependency metadata per derived configuration. `uv.lock` pins the
3.1.3 release from PyPI.

## Error benchmark

```bash
uv run python run_errors.py
```

One small pipeline (a data loader, a model, and a task, in `common/components.py`)
is configured with seven implementations, one directory per implementation under
`libraries/`. Each implementation runs a derived configuration that sets the
number of epochs to 5, written in the idiom of its library:

| Implementation | Derived configuration |
|---|---|
| `cinnamon` | `StudyTaskConfig`, a subclass of the task configuration |
| `hydra_yaml`, `hydra_structured` | `conf/study.yaml`, a primary config that extends `conf/config.yaml` |
| `gin` | `study.gin`, which includes `config.gin` |
| `fiddle` | `study_config()`, which modifies the result of `task_config()` |
| `jsonargparse` | `study.yaml`, parsed after `config.yaml` |
| `confection` | `study.cfg`, merged into `config.cfg` |

Every case runs in two setups:

- plain: each implementation configures the shared components, which validate
  nothing;
- declared: each implementation configures the subclasses in
  `common/declared.py`, whose signatures annotate the ranges with Pydantic types
  and whose constructors validate the ranges and the `heads_divide_hidden`
  condition through a Pydantic model. The harness replaces `common.components`
  with `common.declared` in a copy of each implementation, so every library
  receives the declarations of the cinnamon configurations.

The benchmark injects eight configuration errors (`errors.py`), each written as
the edit a user would make to the configuration source of an implementation:

| Error | Edit |
|---|---|
| E1 | unknown parameter: `hiden_size`, meant to set the hidden size to 128 |
| E2 | wrong type: batch size `"sixteen"` |
| E3 | out-of-range value: dropout 1.5, valid range [0, 1) |
| E4 | violated condition: hidden size 100 with 8 heads |
| E5 | unresolved reference: the model configuration misspelled as `transformr` |
| E6 | sweep with an out-of-range value: dropout in {0.1, 1.5} |
| E7 | unknown parameter in the derived configuration: `epcohs`, meant to set 5 epochs |
| E8 | misspelled component path: `DataLoder` |

Every case runs in a fresh copy of the implementation directory and a fresh
process, and the harness records the first stage that does not complete:

- `load`: the configuration is parsed and resolved, and no component is constructed;
- `construction`: the components are constructed;
- `run`: the task runs;
- `not detected`: the run completes with the wrong configuration.

The harness writes `results/errors.json`, with the last error lines of each case
and machine-local paths replaced by placeholders, and `results/errors.md`.

### Comparison rules

1. Every implementation uses the shared components unchanged. The components
   import no configuration library and validate nothing, so each implementation
   adds only a configuration layer.
2. In the plain setup, each implementation declares in its configuration layer
   every check that its library supports:
   - cinnamon: types and ranges in `Param`, and the condition with `add_condition`;
   - Hydra (structured): dataclass schemas for the loader, the model, and the
     task, checked while composing, with ranges and the condition in
     `__post_init__`, which `OmegaConf.to_object` runs before construction;
   - Confection: Pydantic types in the signatures of the registered functions.
3. jsonargparse and Fiddle read types from the component signatures, so in the
   plain setup they see only the `int` and `float` annotations of the shared
   components. Ranges there would require library types inside the components.
4. E6 needs a sweep, so it applies only to the implementations that run one:
   cinnamon variants and Hydra multirun. Fiddle sweeps are not used.

### Limits

- The pipeline is small and synthetic, and the cinnamon author chose the errors.
  E7 and E8 are two errors that cinnamon detects only at construction:
  `Registry.build` neither compares configuration parameters with component
  signatures nor imports components. `cmn-check` reports E8 as a warning, and
  `cmn-check --deep` reports both as errors, but the benchmark runs
  `Registry.build` only.
- The benchmark records the stage that stops a case, not the quality of the
  error message.
- Confection 1.3.4 accepts the Pydantic ranges of the registered functions
  without enforcing them, as the docstring of
  `libraries/confection/registered.py` explains.
- Fiddle offers a type checker only in a private module
  (`fiddle._src.validation.check_types`), which the implementation does not use.

## Sweep-cost benchmark

```bash
uv run python run_sweep_cost.py
```

The sweep varies the dropout of the pipeline model over N values (10, 100, and
1,000), so every library produces N pipeline configurations. The timed region
starts after imports and ends when every configuration is produced and
validated, before any component is constructed:

- cinnamon: `Registry.build`, which also checks ranges and the condition;
- Hydra (YAML): one `compose` call per value;
- Hydra (structured): one `compose` call per value, followed by
  `OmegaConf.to_object`, which runs the checks of the schemas.

The Hydra times exclude launching the runs of a multirun. Each measurement runs
in a fresh process, and `results/sweep_cost.json` and `results/sweep_cost.md`
report the median of five runs. Gin, Fiddle, jsonargparse, and Confection are
not timed, since their implementations run no sweep.

## Feature comparison

`features.md` compares the libraries feature by feature, with a source for every
cell. It was checked on 2026-12-12 against the versions that `uv.lock` pins,
including cinnamon 3.1.3, with the snippets in `features-snippets/`.

## Sanity check

`./sanity_check.sh [library ...]` runs each implementation without injected
errors, all of them by default, and checks that it completes every stage with
the derived configuration (5 epochs). `run_errors.py` performs the same check
before injecting errors.
