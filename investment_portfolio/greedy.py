from __future__ import annotations

from typing import List, Tuple

from .models import Stock


def greedy_by_ratio(stocks: List[Stock], budget: int) -> Tuple[float, List[Stock]]:
    """Жадный алгоритм: сортировка по profit/cost и попытка набрать портфель.

    Важно: для 0/1 рюкзака это не гарантирует оптимум — нужно для сравнения.
    """

    if budget < 0:
        raise ValueError("budget должен быть >= 0")

    def key(s: Stock) -> float:
        if s.cost <= 0:
            return float("inf")
        return float(s.profit) / float(s.cost)

    ordered = sorted(stocks, key=key, reverse=True)

    total_cost = 0
    total_profit = 0.0
    selected: List[Stock] = []

    for s in ordered:
        if total_cost + s.cost <= budget:
            selected.append(s)
            total_cost += s.cost
            total_profit += float(s.profit)

    return total_profit, selected
