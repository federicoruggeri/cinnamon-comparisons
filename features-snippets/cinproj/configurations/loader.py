from cinnamon.configuration import Configuration, Param
from cinnamon.registry import register_class, RegistrationKey
@register_class(name='loader', namespace='demo', component='components.loader.Loader')
class LoaderConfig(Configuration):
    batch_size: int = Param(32, ge=1, variants=[64])
@register_class(name='pipe', namespace='demo', component='components.loader.Pipe')
class PipeConfig(Configuration):
    loader: RegistrationKey = Param(RegistrationKey(name='loader', namespace='demo'))
