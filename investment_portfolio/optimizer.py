from __future__ import annotations

from dataclasses import dataclass
from math import floor
from typing import List, Tuple

from .models import Bond, Stock


@dataclass(slots=True)
class _ReconstructionStep:
    prev_budget: int
    item_index: int


class InvestmentOptimizer:
    """Оптимизатор инвестиционного портфеля (ДП 1D/2D/3D)."""

    def max_profit_1d(self, stocks: List[Stock], budget: int) -> Tuple[float, List[Stock]]:
        """0/1 рюкзак по бюджету.

        dp[k] — максимальная прибыль при бюджете k.
        Возвращает максимальную прибыль и список выбранных акций.
        """

        if budget < 0:
            raise ValueError("budget должен быть >= 0")

        dp: List[float] = [0.0] * (budget + 1)
        parent: List[_ReconstructionStep | None] = [None] * (budget + 1)

        for i, stock in enumerate(stocks):
            if stock.cost < 0:
                raise ValueError("Стоимость акции не может быть отрицательной")
            if stock.cost == 0:
                # Нулевую стоимость здесь запрещаем, чтобы не получить бесконечную прибыль.
                raise ValueError("Акция с cost=0 не поддерживается")

            for k in range(budget, stock.cost - 1, -1):
                candidate = dp[k - stock.cost] + float(stock.profit)
                if candidate > dp[k] + 1e-12:
                    dp[k] = candidate
                    parent[k] = _ReconstructionStep(prev_budget=k - stock.cost, item_index=i)
                elif abs(candidate - dp[k]) <= 1e-12:
                    # Тай-брейк: при равной прибыли предпочитаем меньшие затраты (более «экономный» портфель).
                    if parent[k] is not None:
                        current_prev = parent[k].prev_budget
                        if (k - stock.cost) > current_prev:
                            # Больший prev_budget => меньшая потраченная сумма (k - prev_budget)
                            parent[k] = _ReconstructionStep(prev_budget=k - stock.cost, item_index=i)

        best_budget = 0
        best_profit = dp[0]
        for k in range(1, budget + 1):
            if dp[k] > best_profit + 1e-12:
                best_profit = dp[k]
                best_budget = k
            elif abs(dp[k] - best_profit) <= 1e-12 and k < best_budget:
                # При равной прибыли предпочитаем меньший использованный бюджет.
                best_budget = k

        selected: List[Stock] = []
        k = best_budget
        while k > 0 and parent[k] is not None:
            step = parent[k]
            selected.append(stocks[step.item_index])
            k = step.prev_budget

        selected.reverse()
        return best_profit, selected

    def max_profit_2d(
        self,
        stocks: List[Stock],
        bonds: Bond,
        total_budget: int,
        risk_limit: float,
    ) -> Tuple[float, int, int]:
        """Оптимизация: акции (0/1) + облигации, при лимите на долю акций.

        risk_limit — максимум доли бюджета, которую можно вложить в акции (например 0.5).
        Возвращает (прибыль, сумма_в_акции, сумма_в_облигации).
        """

        if total_budget < 0:
            raise ValueError("total_budget должен быть >= 0")
        if not (0.0 <= risk_limit <= 1.0):
            raise ValueError("risk_limit должен быть в диапазоне [0; 1]")

        max_stock_budget = int(floor(total_budget * risk_limit))

        n = len(stocks)
        dp: List[List[float]] = [[0.0] * (max_stock_budget + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            stock = stocks[i - 1]
            for j in range(0, max_stock_budget + 1):
                dp[i][j] = dp[i - 1][j]
                if stock.cost <= j:
                    candidate = dp[i - 1][j - stock.cost] + float(stock.profit)
                    if candidate > dp[i][j] + 1e-12:
                        dp[i][j] = candidate

        best_profit = -1.0
        best_stock_amount = 0
        for j in range(0, max_stock_budget + 1):
            stocks_profit = dp[n][j]
            bonds_amount = total_budget - j
            bonds_profit = float(bonds_amount) * float(bonds.rate)
            total_profit = stocks_profit + bonds_profit

            if total_profit > best_profit + 1e-12:
                best_profit = total_profit
                best_stock_amount = j
            elif abs(total_profit - best_profit) <= 1e-12 and j < best_stock_amount:
                best_stock_amount = j

        best_bonds_amount = total_budget - best_stock_amount
        return best_profit, best_stock_amount, best_bonds_amount

    def max_profit_3d(
        self,
        stocks: List[Stock],
        bonds: Bond,
        total_budget: int,
        risk_limit: float,
        total_years: int,
    ) -> Tuple[float, int, int]:
        """Расширение: 3-е измерение — временной горизонт (ограничение по годам).

        У каждой акции есть duration_years: сколько лет «занимает» инвестиция.
        Выбираем набор акций (0/1), чтобы:
        - не превысить бюджет на акции (risk_limit * total_budget)
        - не превысить total_years по суммарной длительности
        Остаток бюджета идет в облигации.
        """

        if total_years < 0:
            raise ValueError("total_years должен быть >= 0")
        if total_budget < 0:
            raise ValueError("total_budget должен быть >= 0")
        if not (0.0 <= risk_limit <= 1.0):
            raise ValueError("risk_limit должен быть в диапазоне [0; 1]")

        max_stock_budget = int(floor(total_budget * risk_limit))
        n = len(stocks)

        # dp[i][j][t] — макс. прибыль, рассматривая первые i акций, инвестируя j в акции, тратя t лет.
        dp = [[[0.0] * (total_years + 1) for _ in range(max_stock_budget + 1)] for _ in range(n + 1)]

        for i in range(1, n + 1):
            stock = stocks[i - 1]
            if stock.duration_years < 0:
                raise ValueError("duration_years не может быть отрицательным")

            for j in range(0, max_stock_budget + 1):
                for t in range(0, total_years + 1):
                    best = dp[i - 1][j][t]
                    if stock.cost <= j and stock.duration_years <= t:
                        candidate = dp[i - 1][j - stock.cost][t - stock.duration_years] + float(stock.profit)
                        if candidate > best + 1e-12:
                            best = candidate
                    dp[i][j][t] = best

        best_profit = -1.0
        best_stock_amount = 0
        for j in range(0, max_stock_budget + 1):
            stocks_profit = max(dp[n][j])
            bonds_amount = total_budget - j
            bonds_profit = float(bonds_amount) * ((1.0 + float(bonds.rate)) ** float(total_years) - 1.0)
            total_profit = stocks_profit + bonds_profit

            if total_profit > best_profit + 1e-12:
                best_profit = total_profit
                best_stock_amount = j

        best_bonds_amount = total_budget - best_stock_amount
        return best_profit, best_stock_amount, best_bonds_amount
