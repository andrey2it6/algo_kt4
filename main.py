from __future__ import annotations

from investment_portfolio.models import Bond, Stock
from investment_portfolio.optimizer import InvestmentOptimizer
from investment_portfolio.visualization import plot_profit_vs_budget
from investment_portfolio.greedy import greedy_by_ratio


def main() -> None:
    optimizer = InvestmentOptimizer()

    stocks = [
        Stock(name="Акция 1", cost=100, profit=10),
        Stock(name="Акция 2", cost=200, profit=30),
        Stock(name="Акция 3", cost=150, profit=20),
    ]
    budget = 300

    profit_1d, selected = optimizer.max_profit_1d(stocks=stocks, budget=budget)
    print("Одномерное ДП")
    print(f"Макс. прибыль: {profit_1d}")
    print("Выбранные акции:")
    for s in selected:
        print(f"- {s.name}: стоимость={s.cost}, прибыль={s.profit}")

    # Двумерное ДП: лимит на акции + облигации с фиксированной доходностью
    bond = Bond(name="Облигации", rate=0.05)
    risk_limit = 0.5
    profit_2d, stocks_amount, bonds_amount = optimizer.max_profit_2d(
        stocks=stocks,
        bonds=bond,
        total_budget=budget,
        risk_limit=risk_limit,
    )
    print("\nДвумерное ДП")
    print(f"В акции: {stocks_amount}")
    print(f"В облигации: {bonds_amount}")
    print(f"Итоговая прибыль: {profit_2d}")

    # Сравнение с жадным алгоритмом (по прибыль/стоимость)
    greedy_profit, greedy_selected = greedy_by_ratio(stocks=stocks, budget=budget)
    print("\nЖадный алгоритм (profit/cost)")
    print(f"Прибыль: {greedy_profit}")
    print("Выбранные акции:")
    for s in greedy_selected:
        print(f"- {s.name}: стоимость={s.cost}, прибыль={s.profit}")

    # Визуализация: прибыль от бюджета
    plot_profit_vs_budget(stocks=stocks, max_budget=budget)


if __name__ == "__main__":
    main()
