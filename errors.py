"""Injected configuration errors, written as the edit a user would make.

Each mutation is a list of (file, old, new) replacements on the configuration
source of one implementation. `old` must occur exactly once in the file. None
marks an error that the implementation cannot express, since it runs no sweep.
"""

ERRORS = {
    "E1": "unknown parameter (hiden_size, meant to set the hidden size to 128)",
    "E2": "wrong type (batch_size set to the string 'sixteen')",
    "E3": "out-of-range value (dropout 1.5, valid range [0, 1))",
    "E4": "violated condition (hidden size 100 with 8 heads)",
    "E5": "unresolved reference (misspelled model configuration, transformr)",
    "E6": "sweep with an out-of-range value (dropout in {0.1, 1.5})",
    "E7": "unknown parameter in a derived configuration (epcohs, meant to set 5 epochs)",
    "E8": "misspelled component path (DataLoder)",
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
    "E7": [("conf/study.yaml", "  epochs: 5", "  epcohs: 5")],
    "E8": [("conf/loader/default.yaml", "common.components.DataLoader", "common.components.DataLoder")],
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
        "E7": [(_CMN, "    epochs: int = Param(5, ge=1)", "    epcohs: int = Param(5, ge=1)")],
        "E8": [(_CMN, 'component="common.components.DataLoader"', 'component="common.components.DataLoder"')],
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
        "E7": [("study.gin", "Task.epochs = 5", "Task.epcohs = 5")],
        "E8": [("child.py", "components.DataLoader)", "components.DataLoder)")],
    },
    "fiddle": {
        "E1": [("experiment.py", "hidden_size=64", "hiden_size=128")],
        "E2": [("experiment.py", "batch_size=16", 'batch_size="sixteen"')],
        "E3": [("experiment.py", "dropout=0.1", "dropout=1.5")],
        "E4": [("experiment.py", "hidden_size=64", "hidden_size=100")],
        "E5": [("experiment.py", "model=model,", "model=modl,")],
        "E6": None,
        "E7": [("experiment.py", "config.epochs = 5", "config.epcohs = 5")],
        "E8": [("experiment.py", "import DataLoader, Model, Task", "import DataLoder, Model, Task")],
    },
    "jsonargparse": {
        "E1": [("config.yaml", "hidden_size: 64", "hiden_size: 128")],
        "E2": [("config.yaml", "batch_size: 16", "batch_size: sixteen")],
        "E3": [("config.yaml", "dropout: 0.1", "dropout: 1.5")],
        "E4": [("config.yaml", "hidden_size: 64", "hidden_size: 100")],
        "E5": [("config.yaml", "class_path: common.components.Model", "class_path: common.components.Modl")],
        "E6": None,
        "E7": [("study.yaml", "  epochs: 5", "  epcohs: 5")],
        "E8": [("config.yaml", "class_path: common.components.DataLoader", "class_path: common.components.DataLoder")],
    },
    "confection": {
        "E1": [("config.cfg", "hidden_size = 64", "hiden_size = 128")],
        "E2": [("config.cfg", "batch_size = 16", 'batch_size = "sixteen"')],
        "E3": [("config.cfg", "dropout = 0.1", "dropout = 1.5")],
        "E4": [("config.cfg", "hidden_size = 64", "hidden_size = 100")],
        "E5": [("config.cfg", '@models = "transformer.v1"', '@models = "transformr.v1"')],
        "E6": None,
        "E7": [("study.cfg", "epochs = 5", "epcohs = 5")],
        "E8": [("registered.py", "import DataLoader, Model, Task", "import DataLoder, Model, Task")],
    },
}
