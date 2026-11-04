# Feature comparison: cinnamon and related configuration libraries

Checked on **2026-11-04**. Versions are the latest PyPI releases on that date (from `https://pypi.org/pypi/<name>/json`, upload date in brackets).

| Library | PyPI distribution | Version checked | Notes |
|---|---|---|---|
| cinnamon | `cinnamon-core` | 2.3.0 (2026-10-26) | Source cited at git tag `v2.3.0` of https://github.com/nlp-unibo/cinnamon (identical to the wheel; HEAD only adds license headers). Docs: https://nlp-unibo.github.io/cinnamon/ (doc sources unchanged since `v2.3.0`) |
| Hydra | `hydra-core` | 1.3.8 (2026-10-25) | Docs quoted from `website/versioned_docs/version-1.3` at tag `v1.3.8` |
| OmegaConf | `omegaconf` | 2.4.0 is latest (2026-10-09); **2.3.1 tested**, because `hydra-core==1.3.8` requires `omegaconf>=2.2,<2.4` | Docs quoted from tag `v2.3.1` |
| gin-config | `gin-config` | 0.5.0 (2021-11-03) | Source cited from the 0.5.0 wheel; docs from GitHub `master` (`docs/index.md`; no 0.5.0 tag exists) |
| Fiddle | `fiddle` | 0.3.1 (2026-10-22) | Source cited from the 0.3.1 wheel; docs from GitHub `main` |
| jsonargparse | `jsonargparse` | 4.53.0 (2026-10-23) | `DOCUMENTATION.rst` at tag `v4.53.0` (rendered at https://jsonargparse.readthedocs.io/en/v4.53.0/). LightningCLI (`lightning` 2.6.6, 2026-09-10) builds on it |
| confection | `confection` | 1.3.4 (2026-10-26) | Source cited from the 1.3.4 wheel; README from GitHub `main` (commit of 2026-10-26) |
| catalogue | `catalogue` | 2.0.10 (2023-09-25) | Tag `v2.0.10` |
| AllenNLP | `allennlp` | 2.10.1 (2022-10-18) | Archived / maintenance mode. Source at tag `v2.10.1`. Not executed: its pinned dependencies (old torch) do not install on Python 3.12, so every AllenNLP cell is from source |

Snippets were run in a separate virtual environment (Python 3.12.14). The snippet files are in `features-snippets/`.

## Compact table

Columns: (1) config language; (2) type validation before component code runs; (3) value constraints (range/enum) on parameters; (4) cross-field constraints; (5) component code must import/decorate/subclass the framework; (6) nested composition/dependencies; (7) variant enumeration / sweeps; (8) whole-project validation without constructing components; (9) command-line overrides; (10) reuse of configs across projects/packages; (11) run tracking / logging of the resolved config; (12) per-parameter description declared at definition and introspectable; (13) attributes co-located at a parameter's declaration (T = type, D = default, R = range constraint, Desc = description, V = variants/alternative values); (14) selecting a whole experiment by a single identifier.

| Library | 1 Language | 2 Types | 3 Value constr. | 4 Cross-field | 5 Code coupling | 6 Nesting | 7 Sweeps | 8 Dry check | 9 CLI overrides | 10 Cross-project reuse | 11 Run tracking | 12 Param description | 13 Co-located attrs | 14 Single-id selection |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cinnamon 2.3.0 | Python (Pydantic classes) | Yes | Yes | Yes | No | Yes | Yes | Yes (a) | **No** (b) | Yes | **Partial** (c) | Yes | T, D, R, Desc, V | Yes (registration key) |
| Hydra 1.3.8 + OmegaConf 2.3.1 | YAML (+ Python dataclasses) | Partial (d) | Partial (e) | Partial (f) | No | Yes | Yes | Partial (g) | Yes | Yes | Yes | No | T, D (+ enum via type) | Yes (config name / group choice) |
| gin-config 0.5.0 | Custom `.gin` format | No | No | No | Partial (h) | Yes | No | Partial (i) | Partial (j) | Yes | Partial (k) | No | D (type hints ignored) | Partial (l) |
| Fiddle 0.3.1 | Python (`fdl.Config`) | Partial (m) | No | No | No | Yes | Yes (n) | Partial (o) | Yes | Partial (p) | No | No (q) | T (opt-in check), D | Yes (config function name) |
| jsonargparse 4.53.0 | YAML / JSON / Jsonnet / TOML + CLI | Yes | Yes | Partial (r) | No | Yes | No | Yes (s) | Yes | Partial (p) | Partial (t) | Yes | T, D, R (via type), Desc (docstring) | Partial (l) |
| confection 1.3.4 + catalogue 2.0.10 | Custom `.cfg` (INI + JSON values) | Yes | Partial (u) | Partial (v) | Partial (h) | Yes | No | Yes (w) | Partial (x) | Yes | No | No | T, D (+ enum via `Literal`) | Partial (l) |
| AllenNLP 2.10.1 (archived) | JSON / Jsonnet | Partial (y) | No | No | Yes | Yes | No | No (z) | Yes | Yes | Yes | No | T, D | Partial (l) |

Footnotes:

- (a) `cmn-check` validates keys, the dependency graph and conditions without importing any component. Without `--deep` it checks only that the component's module path exists, not the class name or its `__init__` signature (a binding to a non-existent class passed in our test); `--deep` imports the components to check signatures.
- (b) The `cmn-*` commands only accept `-dir`, `-ext` (and `--strict`/`--deep` for `cmn-check`). Per-build overrides exist only in Python (`build_args` keyword arguments to `Registry.instantiate`/`from_key`).
- (c) `cmn-run` logs `config.model_dump()` through `logging` before building each selected key. There is no run directory, no config file written, no tracker integration. Built components carry `registration_key` and `build_args` so user code can record them.
- (d) Values are type-checked when a Structured Config (dataclass/attrs) schema is used. Plain YAML configs are untyped, and `instantiate` does not check values against the target's signature.
- (e) Enum-typed fields reject values outside the enum. There are no range constraints (`batch_size=-5` accepted).
- (f) No cross-field constraint API. A dataclass `__post_init__` runs only on an explicit `OmegaConf.to_object(cfg)` call, not on composition or overrides.
- (g) `--cfg job` prints the composed config without running the app, and type errors in a structured schema surface during composition. It does not check `_target_` (a non-existent `_target_` printed with exit code 0).
- (h) Gin: `@gin.configurable` is the normal route, and `gin.external_configurable` registers unmodified classes. confection: functions or classes must be registered in a catalogue registry, either with the decorator or with `registry.register(name, func=...)`, which can wrap a plain class.
- (i) `parse_config` rejects unknown configurables and unknown parameter names at parse time. This needs the component modules imported (registration happens on import) and does no type checks.
- (j) Gin parses binding strings, but the flags themselves are defined by the user (the docs show `absl` `DEFINE_multi_string('gin_param', ...)`).
- (k) `gin.operative_config_str()` returns the config that was actually used, but the user has to write it out. The only built-in saver is the TensorFlow-specific `gin.tf.GinConfigSaverHook`.
- (l) Selection is by config file path (`--config file.yaml`, `allennlp train config.jsonnet`, `Config().from_disk(path)`, `--gin_file`). None of these resolves a named experiment.
- (m) No validation by default (`batch_size="abc"` was built). There is an opt-in checker, `fiddle._src.validation.check_types`, in a private module not exported from `fiddle.validation`. Unknown argument names are rejected when the `fdl.Config` is created.
- (n) `DEFINE_fiddle_sweep` enumerates the cartesian product of sweeps into configs. Launching the runs is left to the user.
- (o) An `fdl.Config` graph exists before `fdl.build`, and argument names are bound against signatures when it is created. This needs the component classes imported. Types are not checked unless the private `check_types` is called.
- (p) There is no discovery or search-path mechanism. Fiddle configs are Python functions reused by import, and the CLI accepts dotted paths with `allow_imports=True`. jsonargparse reuses classes by importable `class_path` and config files by path or URL.
- (r) Pydantic/dataclass validators run only at `instantiate`, after sibling components' `__init__` already ran (shown in the snippet). There is no declarative cross-field constraint, only `link_arguments`, which derives values.
- (s) `parse_args` validates the whole config against the class signatures without instantiating (`instantiate` is a separate step), and `--print_config` dumps it. This needs the classes imported.
- (t) jsonargparse core offers `save`/`dump`/`--print_config` but no run tracking. LightningCLI's `SaveConfigCallback` writes `config.yaml` to the trainer's `log_dir`.
- (u) `Literal` is enforced. Range metadata (`Annotated[int, Field(ge=1)]`, `pydantic.PositiveInt`) is not enforced: `batch_size=0` was accepted by `fill` and by `resolve`.
- (v) A top-level Pydantic schema with `@model_validator` is enforced by `Config.validate(schema)`. Inside `registry.resolve(..., schema=...)` it runs after the registered functions have already been called.
- (w) `registry.fill(config)` type-checks the arguments of every registered function and fills defaults without calling any of them. The registered functions must be imported.
- (x) Dot-path overrides are an API argument (`Config.from_disk(..., overrides={"a.b": v})`). There is no CLI parser (spaCy adds one on top).
- (y) `from_params` checks `int`/`bool`/`str`/`float` while it constructs objects recursively, so earlier components may already have been built when a type error is raised. Other annotations are passed through.
- (z) `allennlp train --dry-run` calls `TrainModel.from_params(...)`, which constructs the components, and only then returns.

### Where cinnamon is weaker or only on par

- **(9) Command-line overrides: No.** Hydra, Fiddle, jsonargparse/LightningCLI and AllenNLP all have them.
- **(11) Run tracking: Partial.** It logs the config. Hydra (`.hydra/config.yaml`, `overrides.yaml`, log file per run), AllenNLP (`config.json` in the serialization dir) and LightningCLI (`config.yaml` in `log_dir`) persist it.
- **(7) Sweeps.** cinnamon enumerates variants and `cmn-run` runs the selected keys sequentially. Hydra's multirun has pluggable sweepers and launchers (parallel/cluster); cinnamon has no launcher abstraction.
- **(8) Dry check.** The default `cmn-check` does not verify that the bound class exists in its module (only `--deep` does).
- **(1) Language.** Configs are Python only, with no YAML/JSON config file. Users who want editable data files are better served by Hydra/jsonargparse.

---

## Evidence: cinnamon 2.3.0

Source paths are relative to https://github.com/nlp-unibo/cinnamon at tag `v2.3.0`.

1. **Language: Python.** README.md:23-26: "you define each component's parameters as a typed `Configuration` class backed by [Pydantic]". Source: `cinnamon/configuration.py:69-87` (`Param` wraps `pydantic.Field`).
2. **Types: Yes.** https://nlp-unibo.github.io/cinnamon/concepts/configuration.html: "Pydantic will raise a ``ValidationError`` if the field is omitted at instantiation." (`docsrc/source/concepts/configuration.rst:31`). Snippet `snip/cin.py`: `C(batch_size='abc')` -> `ValidationError ... Input should be a valid integer, unable to parse string as an integer`.
3. **Value constraints: Yes.** concepts/configuration.html (rst:92-113): "For **numeric ranges**, use ``ge`` (≥), ``le`` (≤)..." and "For **discrete allowed values**, use ``Literal``". Snippet: `batch_size=0` with `ge=1` -> `Input should be greater than or equal to 1`; `mode='x'` -> `Input should be 'train' or 'eval'`.
4. **Cross-field: Yes.** concepts/configuration.html (rst:115): "For **cross-field constraints**, use ``@model_validator``". Also `add_condition` (`cinnamon/configuration.py:408-437`). The docs note (rst:257-259): "Conditions registered via ``add_condition`` are evaluated lazily — they are not checked at instantiation time". The registry evaluates them during resolution (`cinnamon/registry.py:1813,1825` `validate_conditions(strict=False)`). Snippet: `C(lo=3, hi=2)` -> `ValidationError ... Value error, lo<hi`.
5. **Code coupling: No.** https://nlp-unibo.github.io/cinnamon/tutorial/registration.html: "A component is an ordinary class — no base class, no decorator." Quickstart (rst:80-81): "There is no base class to inherit and nothing to import". (The *configuration* classes do subclass `cinnamon.configuration.Configuration`.)
6. **Nesting: Yes.** https://nlp-unibo.github.io/cinnamon/tutorial/dependencies.html: "A field typed as ``RegistrationKey`` is a dependency. cinnamon records it as an edge in the dependency graph".
7. **Sweeps: Yes.** https://nlp-unibo.github.io/cinnamon/tutorial/variants.html: "Declare the axes and resolution enumerates the combinations, giving each a key derived from its values." Source: `Configuration.variants`, `cinnamon/configuration.py:511-560` (`itertools.product`). Snippet: 2 alternatives on `batch_size` and 1 on `mode` -> `variants: 5` (3×2 minus the default). Execution: `cmn-run` loops over the selected keys (`cinnamon/cli.py:235-252`).
8. **Dry check: Yes (a).** https://nlp-unibo.github.io/cinnamon/reference/commands.html: "``cmn-check`` is the one to reach for first: it answers "does this project resolve?" and costs nothing, because it never imports a component." Source `cinnamon/cli.py:344-410`. Tested (`snip/cinproj`, the component module does `raise RuntimeError("component module imported!")`): a typo'd dependency key gave `[error] unresolved-key ... did you mean: name=loader--namespace=demo`, exit 1. After the fix: `All bindings are valid!`, exit 0, and the module was not imported. That pass also accepted a binding to non-existent class `components.loader.Pipe`. With `--deep`, every binding reported `[error] component module imported!`.
9. **CLI overrides: No.** `cinnamon/cli.py:61-112` (`_build_parser`) defines only `--directory`, `--run-directory`, `--filename`, `--external-path`, `--strict`, `--deep`. Tested `cmn-check --help` output: `usage: cmn-check [-h] [-dir DIRECTORY] [-ext EXTERNAL_PATH] [--strict] [--deep]`. Python-only overrides: concepts/component.html (rst:185-186): "``build_args`` override values for this build only".
10. **Reuse: Yes.** https://nlp-unibo.github.io/cinnamon/concepts/dependencies.html (rst:387-399): "inform the ``Registry`` where that namespace was declared by passing ``external_directories`` to ``Registry.build()``"; "The ``Registry`` will scan the external project's ``configurations`` folder, register its keys". Also `cmn-* -ext` (`cinnamon/cli.py:90-96`).
11. **Run tracking: Partial (c).** `cinnamon/cli.py:239`: `logger.info(config_info.config.model_dump())` inside `run()`. concepts/component.html (rst:191-205): "A built component carries the key it came from and the arguments it was overridden with". No run-directory or file-writing code in `cinnamon/`.
12. **Param description: Yes.** `Param(..., description=...)` (`cinnamon/configuration.py:69-87`) is passed to Pydantic `Field`. Snippet `snip/desc_cin.py`: `C.model_fields['batch_size'].description` -> `Samples per batch`, and `model_json_schema()` -> `{'default': 32, 'description': 'Samples per batch', 'minimum': 1, ...}`.
13. **Co-located: T, D, R, Desc, V.** README.md:107-108: `batch_size: int  = Param(32, ge=1,  description='Samples per batch', variants=[16, 64])`. Snippet output: `annotation: <class 'int'> | default: 32 | description: Samples per batch | metadata: [Ge(ge=1)] | variants: [16, 64]`.
14. **Single-id selection: Yes.** README.md:28-30: "the full experiment can be reproduced by a single `RegistrationKey`". README.md:123: `Registry.instantiate(name='loader', tags={'default'}, namespace='myproject')`. `cmn-run` selects among `Registry.retrieve_runnable_keys()` (`cinnamon/cli.py:221`).

## Evidence: Hydra 1.3.8 (+ OmegaConf 2.3.1)

Hydra docs paths are relative to `website/versioned_docs/version-1.3/` (tag `v1.3.8`). The snippet is `snip/hy/app.py`: a structured config `Cfg(loader: LoaderCfg(_target_, batch_size: int), mode: Mode enum)`, `@hydra.main`, `instantiate(cfg.loader)` on a plain class.

1. **Language: YAML (+ Python).** https://hydra.cc/docs/tutorials/basic/your_first_app/config_file/: "Hydra configuration files are yaml files and should have the .yaml file extension." (`tutorials/basic/your_first_app/2_config_file.md:12`). Structured configs: https://hydra.cc/docs/tutorials/structured_config/intro/.
2. **Types: Partial (d).** https://hydra.cc/docs/tutorials/structured_config/intro/: "**Runtime type checking** as you compose or mutate your config" (`0_intro.md:15`). Snippet: `loader.batch_size=abc` -> `Error merging override loader.batch_size=abc / Value 'abc' of type 'str' could not be converted to Integer`.
3. **Value constraints: Partial (e).** OmegaConf https://omegaconf.readthedocs.io/en/2.3_branch/structured_config.html: "Runtime validation and conversion works for all supported types, including Enums" (`docs/source/structured_config.rst:165`). Snippet: `mode=test` -> `Invalid value 'test', expected one of [train, eval]`; `loader.batch_size=-5` -> `built: -5 Mode.train` (accepted).
4. **Cross-field: Partial (f).** `grep -rni "validator"` over OmegaConf docs/source and Hydra 1.3 docs finds no validator API (only internal `__post_init__` in `omegaconf/base.py`). Snippet `snip/omc_post.py`: `merged DictConfig accepted: {'lo': 5, 'hi': 2}`, and only `OmegaConf.to_object` -> `ValueError lo<hi`.
5. **Code coupling: No.** https://hydra.cc/docs/advanced/instantiate_objects/overview/: "`_target_` : target class or callable name (str)". Snippet: `class Loader` imports nothing from Hydra and `instantiate(cfg.loader)` built it (`built: 64`). The entry point uses `@hydra.main`.
6. **Nesting: Yes.** instantiate overview (`overview.md:153`): "Hydra will instantiate nested objects recursively by default." Config composition via the defaults list / config groups.
7. **Sweeps: Yes.** https://hydra.cc/docs/tutorials/basic/running_your_app/multi-run/: "python my_app.py --multirun db=mysql,postgresql schema=warehouse,support,school" (`2_multirun.md:31`) and "Sweeping via `hydra.sweeper.params`" (`:58`). Snippet `-m loader.batch_size=16,64` -> `#0 : loader.batch_size=16 ... #1 : loader.batch_size=64`.
8. **Dry check: Partial (g).** https://hydra.cc/docs/tutorials/basic/running_your_app/debugging/: "Print the config for your app without running your function by adding `--cfg` or `-c` to the command line." (`5_debugging.md:9`). Snippet: `loader._target_=nope.Missing --cfg job` printed the config and `exit=0`. Without `--cfg` the same override failed only at instantiation.
9. **CLI overrides: Yes.** https://hydra.cc/docs/tutorials/basic/your_first_app/simple_cli/: "You can add config values via the command line." (`1_simple_cli.md:29`). Snippet: `loader.batch_size=64` -> `built: 64`.
10. **Reuse: Yes.** https://hydra.cc/docs/advanced/search_path/: "The Config Search Path is a list of paths that Hydra searches in order to find **non-primary** configs"; "`pkg://` points to an importable Python module" (`search_path.md:8-16`).
11. **Run tracking: Yes.** https://hydra.cc/docs/tutorials/basic/running_your_app/working_directory/: "`config.yaml`: A dump of the user specified configuration ... `overrides.yaml`: The command line overrides used ... `my_app.log`: A log file created for this run" (`3_working_directory.md:50-55`). Snippet created `outputs/<date>/<time>/.hydra/{config,hydra,overrides}.yaml` and per-job `multirun/.../{0,1}/.hydra`.
12. **Param description: No.** Snippet: `batch_size: int = field(default=32, metadata={"help": "Samples per batch"})`. `python app.py --help` printed the config (`batch_size: 32`) without the help text. OmegaConf's supported structured-config features (`structured_config.rst:37-62`) list types only.
13. **Co-located: T, D (+ enum via type).** Structured config intro (`0_intro.md:19`): "Primitive types (`int`, `bool`, `float`, `str`, `Enums`, `bytes`, `pathlib.Path`)". Range and description are not supported (rows 3 and 12). Sweep values are declared separately (`hydra.sweeper.params` or CLI, row 7).
14. **Single-id selection: Yes.** https://hydra.cc/docs/advanced/hydra-command-line-flags/: "**--config-name,-cn**: Overrides the `config_name` specified in `hydra.main()`." (`hydra-command-line-flags.md:31`). https://hydra.cc/docs/tutorials/basic/your_first_app/config_groups/: "A _**Config Group**_ is a named group with a set of valid options." (`4_config_groups.md:12`).

## Evidence: gin-config 0.5.0

Docs: https://github.com/google/gin-config/blob/master/docs/index.md (line numbers on `master`, commit `bda557d`). Source lines are from the 0.5.0 wheel, `gin/config.py`. Snippet `snip/gin_t.py`.

1. **Language: custom `.gin`.** `gin/config.py:2241-2243` (`parse_config` docstring): "An individual parameter binding has the format / maybe/some/scopes/configurable_name.parameter_name = value". Docs index.md:499: `include 'path/to/another/file.gin'`.
2. **Types: No.** Snippet: `Loader(batch_size: int)` with `Loader.batch_size = 'abc'` -> `parsed; built batch_size = 'abc'`.
3. **Value constraints: No.** There is no constraint API in `gin/config.py`, and the only `Enum` reference is `config.py:2784` (`constant_enum` helper for registering enum constants, not a constraint).
4. **Cross-field: No.** `grep -n validator gin/*.py` returns nothing.
5. **Code coupling: Partial (h).** index.md:38-39: "Any function or class can be marked configurable using the `@gin.configurable` decorator". `gin/config.py:1803-1805` (`external_configurable`): "This alerts Gin to the existence of the class or function `fn_or_cls` in the event that it can't be easily annotated with `@configurable` (for instance, if it is from another project)."
6. **Nesting: Yes.** index.md:190-193: "Gin recognizes any value starting with '`@`' ... as a reference to another configurable function or class."
7. **Sweeps: No.** `grep -rli "sweep\|multirun"` over the installed `gin/` package returns nothing.
8. **Dry check: Partial (i).** Snippet: `parse_config("Loader.batch_sz = 3")` -> `ValueError Configurable 'Loader' doesn't have a parameter named 'batch_sz'.` and `"Missing.x = 3"` -> `No configurable matching 'Missing'.` The type error in row 2 is not caught.
9. **CLI overrides: Partial (j).** index.md:707-708: "Additional "tweaks" to the overall config can be passed as individual bindings via command line flags." The flags are defined by the user (index.md:730-736, `flags.DEFINE_multi_string('gin_param', ...)`) and passed to `gin.parse_config_files_and_bindings` (`gin/config.py:2460`).
10. **Reuse: Yes.** `gin/config.py:2414-2416`: `add_config_file_search_path`: "Adds a path that will be searched for config files by parse_config_file." index.md:493: "One Gin file can include other Gin files". index.md:484: Gin files can `import some.module.spec`.
11. **Run tracking: Partial (k).** index.md:660-662: "Gin provides the `gin.operative_config_str` function, which can be called to retrieve the operative configuration as a string parseable by `gin.parse_config`." TF-only saver: `gin/tf/utils.py:40` `class GinConfigSaverHook(tf_estimator.SessionRunHook)`.
12. **Param description: No.** `grep -n -i "docstring\|description" gin/config.py` finds only internal comments (e.g. l.541 about copying the decorated function's metadata). There is no per-parameter description API.
13. **Co-located: D.** The default lives in the Python signature and the binding sets only a value. Snippet row 2 shows the `int` hint ignored.
14. **Single-id selection: Partial (l).** `gin/config.py:2460` `parse_config_files_and_bindings(config_files, bindings, ...)` takes file paths. The docs' recipe passes `--gin_file` paths (index.md:732-733).

## Evidence: Fiddle 0.3.1

Source lines are from the 0.3.1 wheel (`fiddle/...`). Docs: https://fiddle.readthedocs.io/en/latest/flags_code_lab.html (`docs/flags_code_lab.md` on `main`). Snippet `snip/fdl_t.py`.

1. **Language: Python.** Snippet: `fdl.Config(Pipe, loader=fdl.Config(Loader, batch_size=...))`. Serialized JSON can also be loaded (`flags.py:339`: `--my_config=config_file:path/to/file`).
2. **Types: Partial (m).** Snippet: `fdl.build` with `batch_size="abc"` -> `built nested, batch_size = 'abc'`. Opt-in private checker `fiddle/_src/validation/check_types.py:77` (`check_types`: "Checks that `config`'s values match their type annotations.") -> `["For attribute <config>.loader.batch_size provided type: <class 'str'> is not of annotated/declared type: <class 'int'>"]`. Public `fiddle.validation` exports only `['check_baseline_style', 'check_no_custom_objects', 'get_config_errors']`.
3. **Value constraints: No.** `fiddle/_src/validation/` contains only `baseline_style.py`, `check_types.py` and `no_custom_objects.py`. None declares ranges or choices.
4. **Cross-field: No.** Same listing. There is no validator hook on `Buildable`.
5. **Code coupling: No.** Snippet: plain `class Loader` / `class Pipe` with no Fiddle import, wrapped by `fdl.Config`.
6. **Nesting: Yes.** Snippet: the nested `fdl.Config` built into `Pipe(loader=Loader(...))`.
7. **Sweeps: Yes (n).** `fiddle/_src/absl_flags/sweep_flag.py:22-23`: "Here we support an additional sweep: command, which allows you to specify multiple configs by sweeping over...". `:45-46`: "Multiple sweep: commands can be specified, which will result in taking the product of the separate sweeps." flags_code_lab.md:18-19: "Defines a 'sweep' of multiple custom configurations per binary using the API `DEFINE_fiddle_sweep()`".
8. **Dry check: Partial (o).** Snippet: `fdl.Config(Loader, batch_sz=3)` -> `TypeError Cannot bind arguments to <class '__main__.Loader'>: got an unexpected keyword argument 'batch_sz'` (`fiddle/_src/signatures.py:195`). The type error is caught only by the private `check_types`.
9. **CLI overrides: Yes.** `fiddle/_src/absl_flags/flags.py:331-333`: `--my_config=config:base_config \ --my_config=fiddler:'set_attributes(value="float64")' \ --my_config=set:some_other_attr.enable=True`.
10. **Reuse: Partial (p).** `flags.py:351-354`: "allow_imports: If true, then fully qualified dotted names may be used to specify configs or fiddlers that should be automatically imported."
11. **Run tracking: No.** flags_code_lab.md:116-117: `overrides_applied` "can be useful to log as metadata attached to each experiment launched". Logging is left to the user, and there are no logging or saving calls in `fiddle/_src/absl_flags/` (grep `logging.info` returns nothing outside tests).
12. **Param description: No (q).** `grep -i "docstring\|description"` finds only tag descriptions (`fiddle/_src/tag_type.py:61`: "You must provide a tag description with a docstring.", which describes a *tag*, not a parameter) and function-level docstrings listed by the legacy flags help (`legacy_flags.py:325`).
13. **Co-located: T (opt-in check), D.** Type and default come from the target's signature. Rows 2-4 cover the rest.
14. **Single-id selection: Yes.** `flags.py:331`: `--my_config=config:base_config` selects the config-building function by name.

## Evidence: jsonargparse 4.53.0 (LightningCLI)

Docs: `DOCUMENTATION.rst` at tag `v4.53.0`, rendered at https://jsonargparse.readthedocs.io/en/v4.53.0/. Snippet `snip/jap.py`: `Pipe(loader: Loader, rng: Range)` where `Loader(batch_size: PositiveInt, mode: Literal[...])` and `Range` is a Pydantic model with a `@model_validator`.

1. **Language: YAML/JSON/Jsonnet/TOML + CLI.** DOCUMENTATION.rst:1331-1335: "jsonargparse can parse configuration files ... The default format is YAML. To change it, use the ``parser_mode`` parameter of the parser, e.g. ``ArgumentParser(parser_mode="toml")``." Jsonnet section at rst:3154.
2. **Types: Yes.** rst:422-423: "jsonargparse supports a wide range of argument types and validates values against them, using Python's type hint syntax." Snippet: `--pipe.loader.batch_size=abc` -> `Not of type PositiveInt: invalid literal for int() with base 10: 'abc'`, and `Loader.__init__` was not called.
3. **Value constraints: Yes.** rst:703-706: "``jsonargparse.typing`` has the predefined types :class:`.PositiveInt`, ... and the :func:`.restricted_number_type` function to define new ones". Snippet: `batch_size=0` -> `0 does not conform to restriction v>0`; `mode=test` -> `Expected a typing.Literal['train', 'eval']. Got value: test`.
4. **Cross-field: Partial (r).** Snippet: `--pipe.rng.lo=5 --pipe.rng.hi=2` -> `parsed OK` (`rng parsed as: Namespace(lo=5, hi=2)`). Then `instantiate` printed `Loader.__init__ ran` before `ValidationError ... lo must be < hi`. Argument linking (rst:2823-2824): "value computed from other arguments. The :meth:`link_arguments` parser method does this."
5. **Code coupling: No.** Snippet: plain classes with type hints, no jsonargparse import.
6. **Nesting: Yes.** rst:511-514: "Normal classes can be used as a type. The value is a dict with a ``class_path`` and optionally ``init_args``, and :meth:`instantiate <.ArgumentParser.instantiate>` instantiates all classes in a config object".
7. **Sweeps: No.** `grep -i "sweep\|multirun"` over DOCUMENTATION.rst and the installed `jsonargparse/` package returns nothing.
8. **Dry check: Yes (s).** Snippet: `parse_args([...batch_size=64])` -> `parsed OK (no __init__ called yet): 64`, and `Loader.__init__ ran` printed only on `instantiate`. rst:182-183: "The ``--print_config`` option prints all supported settings with their default values".
9. **CLI overrides: Yes.** rst:1381 example: `parser.parse_args(["--lev1.opt1", "from arg 1", "--config", "example.yaml", "--lev1.opt2", "from arg 2"])`.
10. **Reuse: Partial (p).** rst:1338-1340: "The :py:attr:`.ArgumentParser.default_config_files` property holds patterns of config files to search for". rst:903: `my_tool.py --config http://example.com/config.yaml`.
11. **Run tracking: Partial (t).** rst:405-407 (`dump`/`save`/`--print_config`). LightningCLI `lightning/pytorch/cli.py:222-223` (lightning 2.6.6): "class SaveConfigCallback(Callback): Saves a LightningCLI config to the log_dir when training starts." `cli.py:242`: `config_filename: str = "config.yaml"`.
12. **Param description: Yes.** Snippet `snip/desc_jap.py` (Google-style docstring `batch_size: Samples per batch`): help shows `--loader.batch_size BATCH_SIZE   Samples per batch (type: PositiveInt, default: 32)`.
13. **Co-located: T, D, R (via type), Desc (docstring).** Same snippet: type, restriction, default and description all come from the `__init__` signature and its docstring. There is no variants concept (row 7).
14. **Single-id selection: Partial (l).** rst:188-192: `python example.py --print_config > config.yaml` ... `python example.py --config config.yaml`.

## Evidence: confection 1.3.4 (+ catalogue 2.0.10)

README: https://github.com/explosion/confection (`README.md` on `main`, commit `c1c4713` of 2026-10-26, the 1.3.4 release day). Source lines are from the 1.3.4 wheel. Snippets: `snip/conf_t.py`, `conf_t2.py`, `conf_t3.py`.

1. **Language: custom `.cfg`.** README.md:86-92: "The config format has three main differences from Python's built-in `configparser`: 1. JSON-formatted values."
2. **Types: Yes.** README.md:98-100: "If type hints are available on the function, the argument values (and return value of the function) will be validated against them." Snippet: `batch_size = "abc"` -> `ConfigValidationError ... 'abc' is not <class 'int'>`, raised by `registry.fill` before any function ran.
3. **Value constraints: Partial (u).** Snippet: `mode = "test"` -> `'test' is not typing.Literal['train', 'eval']`. But `PositiveInt` -> `a() ran with 0 / resolve accepted 0`, and `Annotated[int, Field(ge=1)]` -> `b() ran with 0 / resolve accepted 0`. Source `confection/typechecker.py:216-217`: "# Annotated[T, ...] — unwrap to inner type".
4. **Cross-field: Partial (v).** Snippet: `Config({"lo":5,"hi":2}).validate(Schema)` -> `ConfigValidationError ... Value error, lo<hi`. But `registry.resolve(cfg, schema=Schema)` printed `Loader.__init__ ran` before the same error. Source `confection/_registry.py:142-147`: `insert_promises`/`resolve_promises`, then `Config(fixed).validate(schema)`.
5. **Code coupling: Partial (h).** catalogue README.md:115-116: "Create a new registry for a given namespace. Returns a setter function that can be used as a decorator or called with a name and `func` keyword argument." In the snippet, `Loader` is a plain class built by a registered factory `@registry.loaders("loader.v1")`.
6. **Nesting: Yes.** README.md:93-101: "Structured sections. `confection` uses a dot notation to build nested sections" and "If a key starts with `@`, `confection` will interpret its value as the name of a function registry".
7. **Sweeps: No.** `grep -rli "sweep\|multirun"` over the installed `confection/` and `catalogue/` returns nothing.
8. **Dry check: Yes (w).** Snippet: `registry.fill(cfg)` -> `fill OK (no function called)`, and `Loader.__init__ ran` printed only on `resolve`.
9. **CLI overrides: Partial (x).** README.md:215: "`overrides` | `Dict[str, Any]` | Overrides for values and sections. Keys are provided in dot notation, e.g. `"training.dropout"`". Snippet: `from_str(..., overrides={"loader.batch_size": 16})` -> `overrides: 16`.
10. **Reuse: Yes.** catalogue README.md:117-122: "If `entry_points=True` is set, the registry will check for [Python entry points] advertised for the given namespace ... This allows other packages to auto-register functions."
11. **Run tracking: No.** README.md:278: `config.to_disk("./config.cfg")` serializes, but there is no run directory or logging of resolved configs in the source (`confection/*.py`).
12. **Param description: No.** `grep -i "docstring\|description"`: confection has none for parameters. `catalogue/__init__.py:150-170` (`find`) returns the registered *function's* docstring only.
13. **Co-located: T, D (+ enum via `Literal`).** These come from the registered function's signature (row 2-3 snippets). Ranges are not enforced (row 3) and there is no description or variants concept.
14. **Single-id selection: Partial (l).** README.md:145: `config = Config().from_disk("./config.cfg")`. Registry names (`"loader.v1"`) select a *function* inside a config, not an experiment.

## Evidence: AllenNLP 2.10.1 (archived)

All from source at tag `v2.10.1` (https://github.com/allenai/allennlp/tree/v2.10.1). README.md:28: "The AllenNLP library is now in maintenance mode." Not executed (row header note).

1. **Language: JSON/Jsonnet.** `allennlp/common/params.py:15`: `from _jsonnet import evaluate_file, evaluate_snippet`. `params.py:425-430`: `Params.from_file(params_file, params_overrides, ext_vars)`.
2. **Types: Partial (y).** `allennlp/common/from_params.py:359-376`: `elif annotation in {int, bool}: ... raise TypeError(f"Expected {argument_name} to be a {annotation.__name__}.")` (same for `str`, `float`). These checks run inside the recursive `from_params` construction.
3. **Value constraints: No.** `grep -n "Literal\|Enum" allennlp/common/from_params.py` returns nothing. `Params.pop_choice` (`params.py:271-281`, "ensuring that the value is one of the given choices") is an imperative call made inside a class's own `from_params` code, not a declaration on a parameter.
4. **Cross-field: No.** `grep validator allennlp/common/*.py` returns nothing.
5. **Code coupling: Yes.** `allennlp/common/registrable.py:35-39`: "Any class that inherits from `Registrable` gains access to a named registry for its subclasses. To register them, just decorate them with the classmethod `@BaseClass.register(name)`." `from_params.py:510-514`: "class FromParams: Mixin to give a from_params method to classes."
6. **Nesting: Yes.** `from_params.py` (comment before the container handling, after l.376): "it creates by instantiating each value from_params".
7. **Sweeps: No.** `grep -rli "sweep\|multirun" allennlp/` returns nothing (sweeps were in the separate `allennlp-optuna` plugin, not verified here).
8. **Dry check: No (z).** `allennlp/commands/train.py:88-92`: "--dry-run ... do not train a model, but create a vocabulary, show dataset statistics and other training information". `train.py:493-502`: `train_loop = TrainModel.from_params(...)` and then `if dry_run: return None`.
9. **CLI overrides: Yes.** `train.py:71-78`: `"--overrides"` "a json(net) structure used to override the experiment configuration, e.g., '{\"iterator.batch_size\": 16}'".
10. **Reuse: Yes.** `allennlp/common/plugins.py:2-10`: "AllenNLP supports loading "plugins" dynamically. A plugin is just a Python package that provides custom registered classes or additional `allennlp` subcommands." Also `--include-package` (`train.py:118`).
11. **Run tracking: Yes.** `train.py:239`: `params.to_file(os.path.join(serialization_dir, CONFIG_NAME))`, with `CONFIG_NAME = "config.json"` (`models/archival.py:96`). `training/callbacks/wandb.py:20`: `@TrainerCallback.register("wandb")`.
12. **Param description: No.** `grep -i "docstring\|description="` in `allennlp/common/` finds only comments in `from_params.py`/`params.py` and the unrelated `model_card.py`. There is no per-parameter description mechanism.
13. **Co-located: T, D.** These come from the constructor signature that `from_params` reads (`from_params.py:359-376`).
14. **Single-id selection: Partial (l).** `train.py:44`: `"param_path", type=str, help="path to parameter file describing the model to be trained"`.

## UNVERIFIED cells

None. Cells whose claim is an absence (no sweeps, no validator API, no description support) rest on the recorded `grep` over the released package source or documentation plus, where possible, a snippet. They are only as complete as those searches. AllenNLP cells are source-only (not executed).
