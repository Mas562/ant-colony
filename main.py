#!/usr/bin/env python3
"""
🐜 AntColony — Симулятор муравьиной колонии
Точка входа
"""

from simulation import Simulation


def main():
    """Запуск симуляции"""
    print("🐜 AntColony — Симулятор муравьиной колонии")
    print("=" * 45)
    print("Управление:")
    print("  ЛКМ        — добавить еду")
    print("  ПКМ        — рисовать стены")
    print("  Колёсико   — размер кисти")
    print("  Space      — пауза")
    print("  R          — сброс")
    print("  F          — показать/скрыть феромоны")
    print("  +/-        — добавить/убрать муравьёв")
    print("  ESC        — выход")
    print("=" * 45)

    sim = Simulation()
    sim.run()


if __name__ == "__main__":
    main()