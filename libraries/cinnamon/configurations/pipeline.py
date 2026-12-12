from cinnamon.configuration import Configuration, Param
from cinnamon.registry import RegistrationKey, Registry, register

NAMESPACE = "cmp"


class LoaderConfig(Configuration):
    folder: str = Param("data/")
    batch_size: int = Param(16, ge=1)


class ModelConfig(Configuration):
    hidden_size: int = Param(64, ge=1)
    num_heads: int = Param(8, ge=1)
    dropout: float = Param(0.1, ge=0, lt=1)

    def model_post_init(self, context) -> None:
        super().model_post_init(context)
        self.add_condition(
            name="heads_divide_hidden",
            condition=lambda config: config.hidden_size % config.num_heads == 0,
            description="The number of heads must divide the hidden size",
        )


class TaskConfig(Configuration):
    loader: RegistrationKey = Param(RegistrationKey(name="loader", namespace=NAMESPACE))
    model: RegistrationKey = Param(RegistrationKey(name="transformer", namespace=NAMESPACE))
    epochs: int = Param(2, ge=1)


class StudyTaskConfig(TaskConfig):
    epochs: int = Param(5, ge=1)


@register
def register_pipeline():
    Registry.register_configuration(
        LoaderConfig(folder="data/", batch_size=16),
        name="loader", namespace=NAMESPACE, component="common.components.DataLoader",
    )
    Registry.register_configuration(
        ModelConfig(hidden_size=64, num_heads=8, dropout=0.1),
        name="transformer", namespace=NAMESPACE, component="common.components.Model",
    )
    Registry.register_configuration(
        StudyTaskConfig(),
        name="task", namespace=NAMESPACE, component="cmn_components.KeyedTask",
    )
