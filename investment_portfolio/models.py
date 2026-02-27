from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Stock:
    """Акция: дискретный актив (0/1), покупаем целиком или не покупаем."""

    name: str
    cost: int
    profit: float
    duration_years: int = 1


@dataclass(frozen=True, slots=True)
class Bond:
    """Облигации: считаем, что это безрисковый актив с фиксированной ставкой."""

    name: str
    rate: float
