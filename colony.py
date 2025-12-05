"""
Колония муравьёв и система феромонов
"""

import numpy as np
from settings import *


class PheromoneGrid:
    """Сетка феромонов"""

    def __init__(self, width: int, height: int, cell_size: int = PHEROMONE_GRID_SIZE):
        self.cell_size = cell_size
        self.grid_width = width // cell_size + 1
        self.grid_height = height // cell_size + 1

        # Два слоя феромонов: еда и дом
        self.food_pheromone = np.zeros((self.grid_height, self.grid_width), dtype=np.float32)
        self.home_pheromone = np.zeros((self.grid_height, self.grid_width), dtype=np.float32)

    def _to_grid(self, x: float, y: float) -> tuple[int, int]:
        """Конвертация мировых координат в координаты сетки"""
        gx = int(x / self.cell_size)
        gy = int(y / self.cell_size)
        gx = max(0, min(gx, self.grid_width - 1))
        gy = max(0, min(gy, self.grid_height - 1))
        return gx, gy

    def add_food_pheromone(self, x: float, y: float, amount: float):
        """Добавить феромон еды"""
        gx, gy = self._to_grid(x, y)
        self.food_pheromone[gy, gx] = min(1.0, self.food_pheromone[gy, gx] + amount)

    def add_home_pheromone(self, x: float, y: float, amount: float):
        """Добавить феромон дома"""
        gx, gy = self._to_grid(x, y)
        self.home_pheromone[gy, gx] = min(1.0, self.home_pheromone[gy, gx] + amount)

    def get_food_pheromone(self, x: float, y: float) -> float:
        """Получить уровень феромона еды"""
        gx, gy = self._to_grid(x, y)
        return self.food_pheromone[gy, gx]

    def get_home_pheromone(self, x: float, y: float) -> float:
        """Получить уровень феромона дома"""
        gx, gy = self._to_grid(x, y)
        return self.home_pheromone[gy, gx]

    def sample_direction(self, x: float, y: float, current_angle: float,
                         pheromone_type: str, samples: int = 3) -> float:
        """Выбрать направление на основе феромонов"""
        gx, gy = self._to_grid(x, y)

        pheromone = self.food_pheromone if pheromone_type == 'food' else self.home_pheromone

        best_angle = current_angle
        best_strength = 0

        # Проверяем несколько направлений
        angle_range = np.radians(ANT_VISION_ANGLE)

        for i in range(samples):
            # Угол для проверки
            test_angle = current_angle + (i - samples // 2) * (angle_range / samples)

            # Точка впереди
            check_dist = ANT_VISION_RANGE / self.cell_size
            check_x = int(gx + np.cos(test_angle) * check_dist)
            check_y = int(gy + np.sin(test_angle) * check_dist)

            if 0 <= check_x < self.grid_width and 0 <= check_y < self.grid_height:
                strength = pheromone[check_y, check_x]
                if strength > best_strength:
                    best_strength = strength
                    best_angle = test_angle

        return best_angle, best_strength

    def update(self):
        """Обновление феромонов — испарение и диффузия"""
        # Испарение
        self.food_pheromone *= PHEROMONE_EVAPORATION
        self.home_pheromone *= PHEROMONE_EVAPORATION

        # Диффузия (размытие)
        if PHEROMONE_DIFFUSION > 0:
            from scipy.ndimage import uniform_filter
            self.food_pheromone = uniform_filter(self.food_pheromone, size=3, mode='constant')
            self.home_pheromone = uniform_filter(self.home_pheromone, size=3, mode='constant')

        # Обнуляем очень слабые феромоны
        self.food_pheromone[self.food_pheromone < 0.001] = 0
        self.home_pheromone[self.home_pheromone < 0.001] = 0

    def reset(self):
        """Сброс феромонов"""
        self.food_pheromone.fill(0)
        self.home_pheromone.fill(0)


class Colony:
    """Муравьиная колония (гнездо)"""

    def __init__(self, x: int, y: int, radius: int = COLONY_RADIUS):
        self.x = x
        self.y = y
        self.radius = radius
        self.food_stored = 0

    def is_inside(self, x: float, y: float) -> bool:
        """Проверка, находится ли точка внутри колонии"""
        dist = np.sqrt((self.x - x) ** 2 + (self.y - y) ** 2)
        return dist < self.radius

    def deposit_food(self):
        """Муравей принёс еду"""
        self.food_stored += 1

    def reset(self):
        """Сброс колонии"""
        self.food_stored = 0