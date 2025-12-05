"""
Класс муравья
"""

import numpy as np
from enum import Enum
from settings import *


class AntState(Enum):
    SEARCHING = 1  # Ищет еду
    RETURNING = 2  # Возвращается с едой


class Ant:
    """Муравей"""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.angle = np.random.uniform(0, 2 * np.pi)
        self.speed = ANT_SPEED
        self.state = AntState.SEARCHING
        self.has_food = False

        # Время с последнего поворота (для плавности)
        self.wander_angle = 0

        # Счётчик времени (для затухания феромонов)
        self.pheromone_strength = PHEROMONE_STRENGTH

    def update(self, world, colony, pheromones):
        """Обновление состояния муравья"""
        # Ослабляем силу феромонов со временем
        self.pheromone_strength *= 0.999

        if self.state == AntState.SEARCHING:
            self._search_for_food(world, colony, pheromones)
        else:
            self._return_to_colony(world, colony, pheromones)

        # Движение
        self._move(world)

        # Оставляем феромоны
        self._leave_pheromone(pheromones)

    def _search_for_food(self, world, colony, pheromones):
        """Поиск еды"""
        # Проверяем, есть ли еда рядом
        food = world.find_food_near(self.x, self.y, ANT_SIZE * 2)

        if food:
            if food.take():
                self.has_food = True
                self.state = AntState.RETURNING
                self.angle += np.pi  # Разворот
                self.pheromone_strength = PHEROMONE_STRENGTH
                return

        # Следуем за феромонами еды
        best_angle, strength = pheromones.sample_direction(
            self.x, self.y, self.angle, 'food'
        )

        if strength > 0.01:
            # Поворачиваем к феромону
            angle_diff = best_angle - self.angle
            self.angle += angle_diff * PHEROMONE_ATTRACTION * strength

        # Случайное блуждание
        self._wander()

    def _return_to_colony(self, world, colony, pheromones):
        """Возвращение в колонию"""
        # Проверяем, дошли ли до колонии
        if colony.is_inside(self.x, self.y):
            colony.deposit_food()
            world.total_food_collected += 1
            self.has_food = False
            self.state = AntState.SEARCHING
            self.angle += np.pi  # Разворот
            self.pheromone_strength = PHEROMONE_STRENGTH
            return

        # Направление к колонии
        to_colony_x = colony.x - self.x
        to_colony_y = colony.y - self.y
        target_angle = np.arctan2(to_colony_y, to_colony_x)

        # Следуем за феромонами дома
        best_angle, strength = pheromones.sample_direction(
            self.x, self.y, self.angle, 'home'
        )

        # Комбинируем направление к дому и феромоны
        if strength > 0.01:
            angle_diff = best_angle - self.angle
            self.angle += angle_diff * PHEROMONE_ATTRACTION * strength * 0.5

        # Всегда немного тянемся к колонии
        angle_diff = target_angle - self.angle
        # Нормализуем разницу углов
        while angle_diff > np.pi:
            angle_diff -= 2 * np.pi
        while angle_diff < -np.pi:
            angle_diff += 2 * np.pi

        self.angle += angle_diff * 0.1

        # Небольшое блуждание
        self._wander(strength=0.1)

    def _wander(self, strength: float = WANDER_STRENGTH):
        """Случайное блуждание"""
        self.wander_angle += np.random.uniform(-0.5, 0.5)
        self.wander_angle *= 0.9  # Затухание
        self.angle += self.wander_angle * strength

    def _move(self, world):
        """Движение муравья"""
        # Вычисляем новую позицию
        new_x = self.x + np.cos(self.angle) * self.speed
        new_y = self.y + np.sin(self.angle) * self.speed

        # Проверка границ
        margin = 10
        if new_x < margin or new_x > WINDOW_WIDTH - margin:
            self.angle = np.pi - self.angle
            new_x = max(margin, min(WINDOW_WIDTH - margin, new_x))

        if new_y < margin or new_y > WINDOW_HEIGHT - margin:
            self.angle = -self.angle
            new_y = max(margin, min(WINDOW_HEIGHT - margin, new_y))

        # Проверка стен
        if world.is_wall(int(new_x), int(new_y)):
            # Отскок от стены
            self.angle += np.random.uniform(np.pi / 2, np.pi)
            return

        self.x = new_x
        self.y = new_y

    def _leave_pheromone(self, pheromones):
        """Оставляем феромоны"""
        amount = self.pheromone_strength / PHEROMONE_STRENGTH * 0.02

        if self.state == AntState.SEARCHING:
            # Ищем еду — оставляем феромон дома (чтобы вернуться)
            pheromones.add_home_pheromone(self.x, self.y, amount)
        else:
            # Несём еду — оставляем феромон еды (чтобы другие нашли)
            pheromones.add_food_pheromone(self.x, self.y, amount * 2)