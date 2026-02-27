from __future__ import annotations

from typing import List

import matplotlib.pyplot as plt

from .models import Stock
from .optimizer import InvestmentOptimizer


def plot_profit_vs_budget(stocks: List[Stock], max_budget: int) -> None:
    """График зависимости максимальной прибыли от бюджета."""

    optimizer = InvestmentOptimizer()

    budgets = list(range(0, max_budget + 1))
    profits = []

    for b in budgets:
        profit, _ = optimizer.max_profit_1d(stocks=stocks, budget=b)
        profits.append(profit)

    plt.figure(figsize=(9, 5))
    plt.plot(budgets, profits)
    plt.title("Зависимость максимальной прибыли от бюджета")
    plt.xlabel("Бюджет")
    plt.ylabel("Максимальная прибыль")
    plt.grid(True)
    plt.tight_layout()
    plt.show()
