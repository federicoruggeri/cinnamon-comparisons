# Where each injected error is caught

## Plain setup

| Framework | E1 | E2 | E3 | E4 | E5 | E6 |
|---|---|---|---|---|---|---|
| cinnamon | load | load | load | load | load | load |
| hydra_yaml | build | run | not detected | not detected | load | not detected, 2 runs completed |
| hydra_structured | load | load | not detected | not detected | load | not detected, 2 runs completed |
| gin | load | run | not detected | not detected | load | n.a. |
| fiddle | load | run | not detected | not detected | load | n.a. |
| jsonargparse | load | load | not detected | not detected | load | n.a. |
| confection | load | load | not detected | not detected | build | n.a. |

## Declared setup

| Framework | E1 | E2 | E3 | E4 | E5 | E6 |
|---|---|---|---|---|---|---|
| cinnamon | load | load | load | load | load | load |
| hydra_yaml | build | build | build | build | load | build, 1 runs completed |
| hydra_structured | load | load | build | build | load | build, 1 runs completed |
| gin | load | build | build | build | load | n.a. |
| fiddle | load | build | build | build | load | n.a. |
| jsonargparse | load | load | load | build | load | n.a. |
| confection | load | load | build | build | build | n.a. |

- E1: misspelled parameter name (hiden_size, meant to set 128)
- E2: wrong value type (batch_size set to the string 'sixteen')
- E3: out-of-range value (dropout 1.5, valid range [0, 1))
- E4: cross-parameter invariant violated (hidden size 100, 8 heads)
- E5: dangling reference to the model configuration (transformr)
- E6: sweep containing one invalid value (dropout in {0.1, 1.5})
