"""
Мир симуляции — еда и препятствия
"""

import pygame
import numpy as np
from settings import *


class FoodSource:
    """Источник еды"""

    def __init__(self, x: int, y: int, amount: int = FOOD_AMOUNT_PER_SOURCE):
        self.x = x
        self.y = y
        self.amount = amount
        self.initial_amount = amount
        self.radius = FOOD_RADIUS

    def take(self) -> bool:
        """Взять единицу еды. Возвращает True если еда есть"""
        if self.amount > 0:
            self.amount -= 1
            return True
        return False

    def is_empty(self) -> bool:
        return self.amount <= 0

    @property
    def fullness(self) -> float:
        """Заполненность от 0 до 1"""
        return self.amount / self.initial_amount if self.initial_amount > 0 else 0


class World:
    """Игровой мир с едой и стенами"""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height

        # Источники еды
        self.food_sources: list[FoodSource] = []

        # Стены (numpy массив для быстрой проверки)
        self.walls = np.zeros((height, width), dtype=bool)

        # Статистика
        self.total_food_collected = 0

    def add_food(self, x: int, y: int, amount: int = FOOD_AMOUNT_PER_SOURCE):
        """Добавить источник еды"""
        # Проверяем, не слишком ли близко к существующей еде
        for food in self.food_sources:
            dist = np.sqrt((food.x - x) ** 2 + (food.y - y) ** 2)
            if dist < FOOD_RADIUS * 3:
                food.amount += amount
                food.initial_amount += amount
                return

        self.food_sources.append(FoodSource(x, y, amount))

    def add_wall(self, x: int, y: int, radius: int = 5):
        """Добавить стену (круглую область)"""
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        self.walls[ny, nx] = True

    def is_wall(self, x: int, y: int) -> bool:
        """Проверка на стену"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.walls[int(y), int(x)]
        return True  # За границами — стена

    def find_food_near(self, x: float, y: float, radius: float) -> FoodSource | None:
        """Найти еду рядом с точкой"""
        for food in self.food_sources:
            if not food.is_empty():
                dist = np.sqrt((food.x - x) ** 2 + (food.y - y) ** 2)
                if dist < radius + food.radius:
                    return food
        return None

    def update(self):
        """Обновление мира"""
        # Удаляем пустые источники еды
        self.food_sources = [f for f in self.food_sources if not f.is_empty()]

    def reset(self):
        """Сброс мира"""
        self.food_sources.clear()
        self.walls.fill(False)
        self.total_food_collected = 0