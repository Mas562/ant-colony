"""
Настройки симуляции муравьиной колонии
"""

# Размеры окна
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

# Цвета
COLORS = {
    'background': (15, 15, 25),
    'colony': (139, 90, 43),
    'colony_glow': (180, 120, 60),
    'ant': (45, 35, 25),
    'ant_with_food': (200, 80, 80),
    'food': (120, 200, 80),
    'wall': (60, 60, 70),
    'pheromone_food': (80, 200, 120),
    'pheromone_home': (100, 150, 255),
    'text': (220, 220, 220),
    'text_dim': (140, 140, 140),
    'ui_bg': (25, 25, 35),
}

# Параметры колонии
COLONY_POSITION = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
COLONY_RADIUS = 25
INITIAL_ANTS = 100

# Параметры муравьёв
ANT_SPEED = 2.5
ANT_SIZE = 3
ANT_VISION_RANGE = 40
ANT_VISION_ANGLE = 120  # градусов

# Параметры феромонов
PHEROMONE_STRENGTH = 500
PHEROMONE_EVAPORATION = 0.995  # коэффициент испарения за кадр
PHEROMONE_DIFFUSION = 0.1
PHEROMONE_GRID_SIZE = 4  # размер ячейки сетки феромонов

# Параметры еды
FOOD_AMOUNT_PER_SOURCE = 100
FOOD_RADIUS = 8

# Физика
MAX_ANTS = 500
WANDER_STRENGTH = 0.3
PHEROMONE_ATTRACTION = 0.8

# FPS
TARGET_FPS = 60