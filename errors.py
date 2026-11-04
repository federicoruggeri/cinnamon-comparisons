"""Injected configuration errors, written as the edit a user would make.

Each mutation is a list of (file, old, new) replacements on one framework's
configuration source. `old` must occur exactly once in the file. None marks an
error the framework cannot express (no built-in sweep).
"""

ERRORS = {
    "E1": "misspelled parameter name (hiden_size, meant to set 128)",
    "E2": "wrong value type (batch_size set to the string 'sixteen')",
    "E3": "out-of-range value (dropout 1.5, valid range [0, 1))",
    "E4": "cross-parameter invariant violated (hidden size 100, 8 heads)",
    "E5": "dangling reference to the model configuration (transformr)",
    "E6": "sweep containing one invalid value (dropout in {0.1, 1.5})",
}

_HYDRA_MODEL = "conf/model/transformer.yaml"
_HYDRA_SWEEP = "  epochs: 2\n\nhydra:\n  sweeper:\n    params:\n      model.dropout: 0.1,1.5\n"
_HYDRA = {
    "E1": [(_HYDRA_MODEL, "hidden_size: 64", "hiden_size: 128")],
    "E2": [("conf/loader/default.yaml", "batch_size: 16", "batch_size: sixteen")],
    "E3": [(_HYDRA_MODEL, "dropout: 0.1", "dropout: 1.5")],
    "E4": [(_HYDRA_MODEL, "hidden_size: 64", "hidden_size: 100")],
    "E5": [("conf/config.yaml", "- model: transformer", "- model: transformr")],
    "E6": [("conf/config.yaml", "  epochs: 2\n", _HYDRA_SWEEP)],
}

_CMN = "configurations/pipeline.py"

MUTATIONS = {
    "cinnamon": {
        "E1": [(_CMN, "ModelConfig(hidden_size=64,", "ModelConfig(hiden_size=128,")],
        "E2": [(_CMN, "batch_size=16)", 'batch_size="sixteen")')],
        "E3": [(_CMN, "dropout=0.1)", "dropout=1.5)")],
        "E4": [(_CMN, "ModelConfig(hidden_size=64,", "ModelConfig(hidden_size=100,")],
        "E5": [(_CMN, 'name="transformer", namespace=NAMESPACE))', 'name="transformr", namespace=NAMESPACE))')],
        "E6": [(_CMN, "Param(0.1, ge=0, lt=1)", "Param(0.1, ge=0, lt=1, variants=[1.5])")],
    },
    "hydra_yaml": _HYDRA,
    "hydra_structured": _HYDRA,
    "gin": {
        "E1": [("config.gin", "Model.hidden_size = 64", "Model.hiden_size = 128")],
        "E2": [("config.gin", "DataLoader.batch_size = 16", "DataLoader.batch_size = 'sixteen'")],
        "E3": [("config.gin", "Model.dropout = 0.1", "Model.dropout = 1.5")],
        "E4": [("config.gin", "Model.hidden_size = 64", "Model.hidden_size = 100")],
        "E5": [("config.gin", "Task.model = @Model()", "Task.model = @Modl()")],
        "E6": None,
    },
    "fiddle": {
        "E1": [("experiment.py", "hidden_size=64", "hiden_size=128")],
        "E2": [("experiment.py", "batch_size=16", 'batch_size="sixteen"')],
        "E3": [("experiment.py", "dropout=0.1", "dropout=1.5")],
        "E4": [("experiment.py", "hidden_size=64", "hidden_size=100")],
        "E5": [("experiment.py", "model=model,", "model=modl,")],
        "E6": None,
    },
    "jsonargparse": {
        "E1": [("config.yaml", "hidden_size: 64", "hiden_size: 128")],
        "E2": [("config.yaml", "batch_size: 16", "batch_size: sixteen")],
        "E3": [("config.yaml", "dropout: 0.1", "dropout: 1.5")],
        "E4": [("config.yaml", "hidden_size: 64", "hidden_size: 100")],
        "E5": [("config.yaml", "class_path: common.components.Model", "class_path: common.components.Modl")],
        "E6": None,
    },
    "confection": {
        "E1": [("config.cfg", "hidden_size = 64", "hiden_size = 128")],
        "E2": [("config.cfg", "batch_size = 16", 'batch_size = "sixteen"')],
        "E3": [("config.cfg", "dropout = 0.1", "dropout = 1.5")],
        "E4": [("config.cfg", "hidden_size = 64", "hidden_size = 100")],
        "E5": [("config.cfg", '@models = "transformer.v1"', '@models = "transformr.v1"')],
        "E6": None,
    },
}
