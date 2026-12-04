import pygame
from enum import Enum, auto


# 核心基础设置
WIDTH = 800
HEIGHT = 700
GRID_SIZE = 25
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = (HEIGHT - 100) // GRID_SIZE


# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (34, 139, 34)  # 森林绿
DARK_GREEN = (0, 100, 0)
LIGHT_GREEN = (144, 238, 144)
GRAY = (100, 100, 100)
DARK_GRAY = (80, 80, 80)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 215, 0)  # 金色
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
BG_COLOR = (245, 245, 245)  # 浅灰白
GRID_LINE_COLOR = (200, 200, 200)
UI_BAR_COLOR = (220, 220, 220)


# 游戏难度设置
class Difficulty(Enum):
    EASY = auto()
    NORMAL = auto()
    HARD = auto()
    HELL = auto()
    ENDLESS_EASY = auto()
    ENDLESS_HARD = auto()


DIFFICULTY_SETTINGS = {
    Difficulty.EASY: {
        "name": "简单模式",
        "fps": 8,
        "special_item_chance": 0.15,
        "is_endless": False
    },
    Difficulty.NORMAL: {
        "name": "普通模式",
        "fps": 12,
        "special_item_chance": 0.10,
        "is_endless": False
    },
    Difficulty.HARD: {
        "name": "困难模式",
        "fps": 18,
        "special_item_chance": 0.08,
        "is_endless": False
    },
    Difficulty.HELL: {
        "name": "地狱模式",
        "fps": 25,
        "special_item_chance": 0.05,
        "is_endless": False
    },
    Difficulty.ENDLESS_EASY: {
        "name": "无尽模式-简单",
        "fps": 8,
        "special_item_chance": 0.15,
        "is_endless": True,
        "speed_increase_per_50": 0.5,
        "max_fps": 25,
        "item_chance_increase": 0.003
    },
    Difficulty.ENDLESS_HARD: {
        "name": "无尽模式-困难",
        "fps": 12,
        "special_item_chance": 0.10,
        "is_endless": True,
        "speed_increase_per_50": 0.8,
        "max_fps": 40,
        "item_chance_increase": 0.005
    }
}


# 道具类型枚举
class ItemType(Enum):
    NORMAL_FOOD = auto()
    SPEED_BOOST = auto()
    WALL_PASS = auto()
    SHIELD = auto()


ITEM_PROPERTIES = {
    ItemType.NORMAL_FOOD: {"color": RED, "score": 10, "duration": 0, "name": "普通食物"},
    ItemType.SPEED_BOOST: {"color": YELLOW, "score": 5, "duration": 5000, "name": "闪电加速"},
    ItemType.WALL_PASS: {"color": CYAN, "score": 5, "duration": 5000, "name": "穿墙术"},
    ItemType.SHIELD: {"color": PURPLE, "score": 5, "duration": 5000, "name": "无敌护盾"}
}


# 胜利条件（仅非无尽模式生效）
WIN_SCORE = 300


# 本地排行榜文件
LEADERBOARD_FILE = "snake_leaderboard.json"


# 音效路径
SOUND_EAT = "sound/Eat.ogg"
SOUND_POWER_UP = "sound/Powerup.wav"
SOUND_GAME_OVER = "sound/Fail.mp3"
SOUND_WIN = "sound/Win.wav"
SOUND_CLICK = "sound/Click.wav"
MUSIC_BG = "music/まらしぃ - 明治十七年の上海アリス.mp3"

# 界面图片路径
MENU_BACKGROUND = "photo/Mainpage.png"
