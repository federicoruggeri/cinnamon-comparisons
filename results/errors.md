# Where each injected error is caught

## Plain setup

| Library | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 |
|---|---|---|---|---|---|---|---|---|
| cinnamon | load | load | load | load | load | load, 1 run completed | construction | construction |
| hydra_yaml | construction | run | not detected | not detected | load | not detected, 2 runs completed | construction | construction |
| hydra_structured | load | load | load | load | load | load, 1 run completed | load | construction |
| gin | load | run | not detected | not detected | load | n.a. | load | load |
| fiddle | load | run | not detected | not detected | load | n.a. | load | load |
| jsonargparse | load | load | not detected | not detected | load | n.a. | load | load |
| confection | load | load | not detected | not detected | construction | n.a. | load | load |

## Declared setup

| Library | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 |
|---|---|---|---|---|---|---|---|---|
| cinnamon | load | load | load | load | load | load, 1 run completed | construction | construction |
| hydra_yaml | construction | construction | construction | construction | load | construction, 1 run completed | construction | construction |
| hydra_structured | load | load | load | load | load | load, 1 run completed | load | construction |
| gin | load | construction | construction | construction | load | n.a. | load | load |
| fiddle | load | construction | construction | construction | load | n.a. | load | load |
| jsonargparse | load | load | load | construction | load | n.a. | load | load |
| confection | load | load | construction | construction | construction | n.a. | load | load |

- E1: unknown parameter (hiden_size, meant to set the hidden size to 128)
- E2: wrong type (batch_size set to the string 'sixteen')
- E3: out-of-range value (dropout 1.5, valid range [0, 1))
- E4: violated condition (hidden size 100 with 8 heads)
- E5: unresolved reference (misspelled model configuration, transformr)
- E6: sweep with an out-of-range value (dropout in {0.1, 1.5})
- E7: unknown parameter in a derived configuration (epcohs, meant to set 5 epochs)
- E8: misspelled component path (DataLoder)
