import json


class DataSerializer:
    def __init__(self) -> None:
        self._container_types = (
            list,
            tuple,
            set,
            frozenset,
            type(dict().keys()),
            type(dict().values()),
            type(dict().items()),
        )
        self._scalar_types = (str, int, float, bool, type(None))

    def normalize(self, obj: object) -> dict | list | str | int | float | bool | None:
        if isinstance(obj, dict):
            return {key: self.normalize(value) for key, value in obj.items()}
        if isinstance(obj, self._container_types):
            return [self.normalize(item) for item in obj]
        if isinstance(obj, self._scalar_types):
            return obj
        return str(obj)

    def validate(self, data: object) -> None:
        if not isinstance(data, (dict, list)):
            raise ValueError("Data must be a dictionary or a list.")

    def serialize(self, data: dict | list, sort_keys: bool = False) -> str:
        self.validate(data)
        normalized = self.normalize(data)
        return json.dumps(normalized, ensure_ascii=False, indent=4, sort_keys=sort_keys)


serializer = DataSerializer()


def normalize_data(obj: object) -> dict | list | str | int | float | bool | None:
    return serializer.normalize(obj)


def validate_data(data: object) -> None:
    serializer.validate(data)


def serialize_data(data: dict | list, sort_keys: bool = False) -> str:
    return serializer.serialize(data, sort_keys=sort_keys)
