from .yellow import YellowStrategy
from .green  import GreenStrategy
from .dataset import DatasetStrategy

_REGISTRY: dict[str, DatasetStrategy] = {
    "yellow": YellowStrategy(),
    "green":  GreenStrategy(),
}

def get_strategy(dataset: str) -> DatasetStrategy:
    ds = (dataset or "").lower().strip()
    if ds not in _REGISTRY:
        raise ValueError(f"dataset inválido: {dataset}. Use {list(_REGISTRY.keys())}")
    return _REGISTRY[ds]