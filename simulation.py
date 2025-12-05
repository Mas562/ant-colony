"""
Главный класс симуляции
"""

import pygame
import numpy as np
from settings import *
from world import World
from colony import Colony, PheromoneGrid
from ant import Ant
from renderer import Renderer


class Simulation:
    """Симуляция муравьиной колонии"""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("🐜 AntColony — Симулятор муравьиной колонии")

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Инициализация компонентов
        self.world = World(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.colony = Colony(*COLONY_POSITION)
        self.pheromones = PheromoneGrid(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.renderer = Renderer(self.screen)

        # Муравьи
        self.ants: list[Ant] = []
        self._spawn_ants(INITIAL_ANTS)

        # Состояние
        self.running = True
        self.paused = False
        self.brush_size = 15

        # Добавляем начальную еду
        self._add_initial_food()

    def _spawn_ants(self, count: int):
        """Создание муравьёв в колонии"""
        for _ in range(count):
            # Спавним в случайной точке внутри колонии
            angle = np.random.uniform(0, 2 * np.pi)
            dist = np.random.uniform(0, self.colony.radius * 0.8)
            x = self.colony.x + np.cos(angle) * dist
            y = self.colony.y + np.sin(angle) * dist
            self.ants.append(Ant(x, y))

    def _add_initial_food(self):
        """Добавление начальных источников еды"""
        # Несколько источников вокруг колонии
        positions = [
            (200, 200),
            (WINDOW_WIDTH - 200, 200),
            (200, WINDOW_HEIGHT - 200),
            (WINDOW_WIDTH - 200, WINDOW_HEIGHT - 200),
            (WINDOW_WIDTH // 2, 100),
        ]

        for x, y in positions:
            self.world.add_food(x, y, FOOD_AMOUNT_PER_SOURCE)

    def run(self):
        """Главный цикл симуляции"""
        while self.running:
            self._handle_events()

            if not self.paused:
                self._update()

            self._render()
            self.clock.tick(TARGET_FPS)

        pygame.quit()

    def _handle_events(self):
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

            elif event.type == pygame.MOUSEWHEEL:
                # Изменение размера кисти
                self.brush_size = max(5, min(50, self.brush_size + event.y * 3))

        # Обработка зажатых кнопок мыши
        mouse_buttons = pygame.mouse.get_pressed()
        mouse_pos = pygame.mouse.get_pos()

        if mouse_buttons[0]:  # ЛКМ — еда
            self.world.add_food(mouse_pos[0], mouse_pos[1], 20)

        if mouse_buttons[2]:  # ПКМ — стены
            self.world.add_wall(mouse_pos[0], mouse_pos[1], self.brush_size)

    def _handle_keydown(self, key):
        """Обработка нажатий клавиш"""
        if key == pygame.K_ESCAPE:
            self.running = False

        elif key == pygame.K_SPACE:
            self.paused = not self.paused

        elif key == pygame.K_r:
            self._reset()

        elif key == pygame.K_f:
            self.renderer.toggle_pheromones()

        elif key == pygame.K_EQUALS or key == pygame.K_PLUS:
            # Добавить муравьёв
            self._spawn_ants(10)

        elif key == pygame.K_MINUS:
            # Убрать муравьёв
            if len(self.ants) > 10:
                self.ants = self.ants[:-10]

    def _reset(self):
        """Сброс симуляции"""
        self.world.reset()
        self.colony.reset()
        self.pheromones.reset()
        self.ants.clear()

        self._spawn_ants(INITIAL_ANTS)
        self._add_initial_food()

    def _update(self):
        """Обновление симуляции"""
        # Обновляем каждого муравья
        for ant in self.ants:
            ant.update(self.world, self.colony, self.pheromones)

        # Обновляем феромоны
        self.pheromones.update()

        # Обновляем мир
        self.world.update()

    def _render(self):
        """Отрисовка"""
        self.renderer.render(
            self.world,
            self.colony,
            self.pheromones,
            self.ants,
            self.paused
        )

        # Показываем курсор кисти при рисовании стен
        if pygame.mouse.get_pressed()[2]:
            mouse_pos = pygame.mouse.get_pos()
            pygame.draw.circle(
                self.screen,
                COLORS['wall'],
                mouse_pos,
                self.brush_size,
                2
            )

        pygame.display.flip()