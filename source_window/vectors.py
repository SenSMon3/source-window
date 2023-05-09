from math import isfinite, sqrt

Vector = tuple[float, ...]


def unit(values: list[float]) -> Vector:
    if not values or any(type(v) not in (float, int) or not isfinite(v) for v in values):
        raise ValueError("invalid embedding")
    norm = sqrt(sum(x * x for x in values))
    if not norm or not isfinite(norm):
        raise ValueError("invalid embedding norm")
    return tuple(v / norm for v in values)


def cosine(a: Vector, b: Vector) -> float:
    if len(a) != len(b):
        raise ValueError("embedding width changed")
    return sum(x * y for x, y in zip(a, b, strict=True))
