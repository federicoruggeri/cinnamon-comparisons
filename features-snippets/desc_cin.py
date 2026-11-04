from cinnamon.configuration import Configuration, Param
class C(Configuration):
    batch_size: int = Param(32, ge=1, description='Samples per batch', variants=[16, 64])
f = C.model_fields['batch_size']
print("annotation:", f.annotation, "| default:", f.default, "| description:", f.description, "| metadata:", f.metadata, "| variants:", C().meta['batch_size'].variants)
print("json schema:", C.model_json_schema()['properties']['batch_size'])
