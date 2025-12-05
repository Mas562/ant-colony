"""
Отрисовка симуляции
"""

import pygame
import numpy as np
from settings import *


class Renderer:
    """Отрисовка всех элементов симуляции"""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)

        # Поверхность для феромонов (с прозрачностью)
        self.pheromone_surface = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA
        )

        # Флаг отображения феромонов
        self.show_pheromones = True

    def render(self, world, colony, pheromones, ants, paused: bool = False):
        """Отрисовка всего"""
        # Фон
        self.screen.fill(COLORS['background'])

        # Феромоны
        if self.show_pheromones:
            self._render_pheromones(pheromones)

        # Стены
        self._render_walls(world)

        # Еда
        self._render_food(world)

        # Колония
        self._render_colony(colony)

        # Муравьи
        self._render_ants(ants)

        # UI
        self._render_ui(world, colony, ants, paused)

    def _render_pheromones(self, pheromones):
        """Отрисовка феромонов"""
        self.pheromone_surface.fill((0, 0, 0, 0))

        cell_size = pheromones.cell_size

        # Отрисовываем каждую ячейку с феромонами
        for gy in range(pheromones.grid_height):
            for gx in range(pheromones.grid_width):
                food_level = pheromones.food_pheromone[gy, gx]
                home_level = pheromones.home_pheromone[gy, gx]

                if food_level > 0.01 or home_level > 0.01:
                    x = gx * cell_size
                    y = gy * cell_size

                    # Смешиваем цвета феромонов
                    r = int(min(255, home_level * 200))
                    g = int(min(255, food_level * 255))
                    b = int(min(255, home_level * 255))
                    a = int(min(150, (food_level + home_level) * 200))

                    if a > 5:
                        pygame.draw.rect(
                            self.pheromone_surface,
                            (r, g, b, a),
                            (x, y, cell_size, cell_size)
                        )

        self.screen.blit(self.pheromone_surface, (0, 0))

    def _render_walls(self, world):
        """Отрисовка стен"""
        # Создаём surface для стен
        wall_points = np.argwhere(world.walls)

        for y, x in wall_points:
            pygame.draw.rect(
                self.screen,
                COLORS['wall'],
                (x, y, 1, 1)
            )

    def _render_food(self, world):
        """Отрисовка еды"""
        for food in world.food_sources:
            # Размер зависит от количества еды
            radius = int(FOOD_RADIUS * (0.3 + 0.7 * food.fullness))

            # Свечение
            glow_radius = radius + 5
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surface,
                (*COLORS['food'][:3], 50),
                (glow_radius, glow_radius),
                glow_radius
            )
            self.screen.blit(
                glow_surface,
                (food.x - glow_radius, food.y - glow_radius)
            )

            # Основной круг
            pygame.draw.circle(
                self.screen,
                COLORS['food'],
                (food.x, food.y),
                radius
            )

            # Текст с количеством
            if food.amount > 0:
                text = self.font_small.render(str(food.amount), True, COLORS['text'])
                text_rect = text.get_rect(center=(food.x, food.y))
                self.screen.blit(text, text_rect)

    def _render_colony(self, colony):
        """Отрисовка колонии"""
        # Свечение
        for i in range(3):
            glow_radius = colony.radius + 15 - i * 5
            glow_alpha = 30 - i * 10
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surface,
                (*COLORS['colony_glow'][:3], glow_alpha),
                (glow_radius, glow_radius),
                glow_radius
            )
            self.screen.blit(
                glow_surface,
                (colony.x - glow_radius, colony.y - glow_radius)
            )

        # Основной круг
        pygame.draw.circle(
            self.screen,
            COLORS['colony'],
            (colony.x, colony.y),
            colony.radius
        )

        # Внутренний круг
        pygame.draw.circle(
            self.screen,
            COLORS['colony_glow'],
            (colony.x, colony.y),
            colony.radius // 2
        )

        # Иконка муравейника
        text = self.font.render("🏠", True, COLORS['text'])
        text_rect = text.get_rect(center=(colony.x, colony.y))
        self.screen.blit(text, text_rect)

    def _render_ants(self, ants):
        """Отрисовка муравьёв"""
        for ant in ants:
            # Цвет зависит от состояния
            if ant.has_food:
                color = COLORS['ant_with_food']
            else:
                color = COLORS['ant']

            # Тело муравья (направленный треугольник)
            size = ANT_SIZE

            # Вершины треугольника
            angle = ant.angle
            front_x = ant.x + np.cos(angle) * size * 2
            front_y = ant.y + np.sin(angle) * size * 2

            left_x = ant.x + np.cos(angle + 2.5) * size
            left_y = ant.y + np.sin(angle + 2.5) * size

            right_x = ant.x + np.cos(angle - 2.5) * size
            right_y = ant.y + np.sin(angle - 2.5) * size

            points = [(front_x, front_y), (left_x, left_y), (right_x, right_y)]

            pygame.draw.polygon(self.screen, color, points)

            # Если несёт еду — показываем
            if ant.has_food:
                pygame.draw.circle(
                    self.screen,
                    COLORS['food'],
                    (int(ant.x), int(ant.y)),
                    2
                )

    def _render_ui(self, world, colony, ants, paused: bool):
        """Отрисовка интерфейса"""
        # Панель статистики
        panel_rect = pygame.Rect(10, 10, 220, 140)
        pygame.draw.rect(self.screen, (*COLORS['ui_bg'], 200), panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['text_dim'], panel_rect, 1, border_radius=10)

        # Статистика
        stats = [
            f"🐜 Муравьёв: {len(ants)}",
            f"🍎 Еда в колонии: {colony.food_stored}",
            f"📦 Источников еды: {len(world.food_sources)}",
            f"🏃 Несут еду: {sum(1 for a in ants if a.has_food)}",
        ]

        y = 20
        for stat in stats:
            text = self.font_small.render(stat, True, COLORS['text'])
            self.screen.blit(text, (20, y))
            y += 28

        # Подсказки управления
        hints_rect = pygame.Rect(10, WINDOW_HEIGHT - 90, 350, 80)
        pygame.draw.rect(self.screen, (*COLORS['ui_bg'], 200), hints_rect, border_radius=10)

        hints = [
            "ЛКМ: еда | ПКМ: стены | Колёсико: размер",
            "Space: пауза | R: сброс | F: феромоны",
            "+/-: муравьи | ESC: выход"
        ]

        y = WINDOW_HEIGHT - 82
        for hint in hints:
            text = self.font_small.render(hint, True, COLORS['text_dim'])
            self.screen.blit(text, (20, y))
            y += 24

        # Индикатор паузы
        if paused:
            pause_text = self.font.render("⏸ ПАУЗА", True, COLORS['text'])
            pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, 30))

            bg_rect = pause_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, COLORS['ui_bg'], bg_rect, border_radius=5)
            self.screen.blit(pause_text, pause_rect)

        # Индикатор феромонов
        if not self.show_pheromones:
            text = self.font_small.render("Феромоны скрыты", True, COLORS['text_dim'])
            self.screen.blit(text, (WINDOW_WIDTH - 150, 10))

    def toggle_pheromones(self):
        """Переключение отображения феромонов"""
        self.show_pheromones = not self.show_pheromones