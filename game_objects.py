import random
import os
import sys
import pygame
import json
import math
from settings import *


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.body = [
            (GRID_WIDTH // 2, GRID_HEIGHT // 2),
            (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
            (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.want_grow = False
        
        self.has_speed_boost = False
        self.has_wall_pass = False
        self.has_shield = False
        self.speed_boost_end = 0
        self.wall_pass_end = 0
        self.shield_end = 0

    def change_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir

    def apply_speed_boost(self, duration_ms):
        self.has_speed_boost = True
        self.speed_boost_end = pygame.time.get_ticks() + duration_ms

    def apply_wall_pass(self, duration_ms):
        self.has_wall_pass = True
        self.wall_pass_end = pygame.time.get_ticks() + duration_ms

    def apply_shield(self, duration_ms):
        self.has_shield = True
        self.shield_end = pygame.time.get_ticks() + duration_ms

    def update_status(self):
        current_time = pygame.time.get_ticks()
        if self.has_speed_boost and current_time > self.speed_boost_end:
            self.has_speed_boost = False
        if self.has_wall_pass and current_time > self.wall_pass_end:
            self.has_wall_pass = False
        if self.has_shield and current_time > self.shield_end:
            self.has_shield = False

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        if self.has_wall_pass:
            new_head_x = new_head[0] % GRID_WIDTH
            new_head_y = new_head[1] % GRID_HEIGHT
            new_head_x = max(0, min(new_head_x, GRID_WIDTH - 1))
            new_head_y = max(0, min(new_head_y, GRID_HEIGHT - 1))
            new_head = (new_head_x, new_head_y)

        self.body.insert(0, new_head)
        if not self.want_grow:
            self.body.pop()
        else:
            self.want_grow = False

    def grow(self):
        self.want_grow = True

    def check_collision(self):
        head = self.body[0]
        
        if not self.has_wall_pass:
            if (head[0] < 0 or head[0] >= GRID_WIDTH or 
                head[1] < 0 or head[1] >= GRID_HEIGHT):
                if self.has_shield:
                    self.has_shield = False
                    head = (
                        max(0, min(head[0], GRID_WIDTH - 1)),
                        max(0, min(head[1], GRID_HEIGHT - 1))
                    )
                    self.body[0] = head
                    return False
                return True
        
        if head in self.body[1:]:
            if self.has_shield:
                self.has_shield = False
                collision_idx = self.body[1:].index(head) + 1
                self.body = self.body[:collision_idx]
                return False
            return True
        
        return False

    def draw(self, screen):
        for i, segment in enumerate(self.body):
            if i == 0:
                if self.has_shield:
                    color = PURPLE
                elif self.has_speed_boost:
                    color = YELLOW
                elif self.has_wall_pass:
                    color = CYAN
                else:
                    color = DARK_GREEN
            else:
                color = LIGHT_GREEN

            rect = (
                segment[0] * GRID_SIZE,
                segment[1] * GRID_SIZE,
                GRID_SIZE - 1,
                GRID_SIZE - 1
            )
            pygame.draw.rect(screen, color, rect)
            
            if i == 0:
                self._draw_eyes(screen, segment)

    def _draw_eyes(self, screen, head_pos):
        head_x, head_y = head_pos
        eye_size = 3
        eye_offset = 6
        
        if self.direction == (1, 0):
            e1 = (head_x * GRID_SIZE + GRID_SIZE - eye_offset, head_y * GRID_SIZE + eye_offset)
            e2 = (head_x * GRID_SIZE + GRID_SIZE - eye_offset, head_y * GRID_SIZE + GRID_SIZE - eye_offset)
        elif self.direction == (-1, 0):
            e1 = (head_x * GRID_SIZE + eye_offset, head_y * GRID_SIZE + eye_offset)
            e2 = (head_x * GRID_SIZE + eye_offset, head_y * GRID_SIZE + GRID_SIZE - eye_offset)
        elif self.direction == (0, -1):
            e1 = (head_x * GRID_SIZE + eye_offset, head_y * GRID_SIZE + eye_offset)
            e2 = (head_x * GRID_SIZE + GRID_SIZE - eye_offset, head_y * GRID_SIZE + eye_offset)
        else:
            e1 = (head_x * GRID_SIZE + eye_offset, head_y * GRID_SIZE + GRID_SIZE - eye_offset)
            e2 = (head_x * GRID_SIZE + GRID_SIZE - eye_offset, head_y * GRID_SIZE + GRID_SIZE - eye_offset)
        
        pygame.draw.circle(screen, WHITE, e1, eye_size)
        pygame.draw.circle(screen, WHITE, e2, eye_size)
        pygame.draw.circle(screen, BLACK, e1, eye_size // 2)
        pygame.draw.circle(screen, BLACK, e2, eye_size // 2)


class Item:
    def __init__(self, snake_body, difficulty, current_score=0):
        self.difficulty = difficulty
        self.current_score = current_score
        self.type = self._random_type()
        self.properties = ITEM_PROPERTIES[self.type]
        self.respawn(snake_body)

    def _random_type(self):
        settings = DIFFICULTY_SETTINGS[self.difficulty]
        base_chance = settings.get("special_item_chance", 0.1)
        
        if settings.get("is_endless", False):
            score_level = self.current_score // 50
            bonus_chance = score_level * settings.get("item_chance_increase", 0.005)
            special_chance = min(base_chance + bonus_chance, 0.5)
        else:
            special_chance = base_chance

        if random.random() < (1 - special_chance):
            return ItemType.NORMAL_FOOD
        return random.choice([ItemType.SPEED_BOOST, ItemType.WALL_PASS, ItemType.SHIELD])

    def respawn(self, snake_body, current_score=0):
        self.current_score = current_score
        self.type = self._random_type()
        self.properties = ITEM_PROPERTIES[self.type]
        
        max_attempts = 1000
        attempts = 0
        while attempts < max_attempts:
            new_pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if new_pos not in snake_body:
                self.position = new_pos
                return
            attempts += 1
        self.position = (0, 0)

    def draw(self, screen):
        rect = (
            self.position[0] * GRID_SIZE,
            self.position[1] * GRID_SIZE,
            GRID_SIZE - 1,
            GRID_SIZE - 1
        )
        color = self.properties["color"]
        
        if self.type != ItemType.NORMAL_FOOD:
            if pygame.time.get_ticks() % 400 < 200:
                color = WHITE
        
        pygame.draw.rect(screen, color, rect)
        
        if self.type != ItemType.NORMAL_FOOD:
            font = pygame.font.Font(None, 20)
            icon_map = {
                ItemType.SPEED_BOOST: "S",
                ItemType.WALL_PASS: "W",
                ItemType.SHIELD: "H"
            }
            text_surf = font.render(icon_map[self.type], True, BLACK)
            text_rect = text_surf.get_rect(
                center=(
                    self.position[0] * GRID_SIZE + GRID_SIZE // 2,
                    self.position[1] * GRID_SIZE + GRID_SIZE // 2
                )
            )
            screen.blit(text_surf, text_rect)


class Leaderboard:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = self._load()

    def _load(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, PermissionError):
            return {"high_scores": {}, "stats": {}}

    def get_high(self, difficulty):
        return self.data.get("high_scores", {}).get(difficulty.name, 0)
    
    def get_stats(self, difficulty):
        stats = self.data.get("stats", {}).get(difficulty.name, {})
        return {
            "wins": stats.get("wins", 0),
            "total_games": stats.get("total_games", 0),
            "best_combo": stats.get("best_combo", 0)
        }

    def save(self, difficulty, score, combo=0):
        current_high = self.get_high(difficulty)
        is_new_record = score > current_high
        
        if is_new_record:
            self.data["high_scores"][difficulty.name] = score
        
        if "stats" not in self.data:
            self.data["stats"] = {}
        if difficulty.name not in self.data["stats"]:
            self.data["stats"][difficulty.name] = {
                "wins": 0,
                "total_games": 0,
                "best_combo": 0
            }
        
        stats = self.data["stats"][difficulty.name]
        stats["total_games"] = stats.get("total_games", 0) + 1
        if combo > stats.get("best_combo", 0):
            stats["best_combo"] = combo
        
        try:
            dir_path = os.path.dirname(self.file_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except PermissionError:
            print(f"[WARNING] 无法保存排行榜：没有文件写入权限（{self.file_path}）")
        except Exception as e:
            print(f"[WARNING] 保存排行榜失败：{str(e)}")
        
        return is_new_record
    
    def record_win(self, difficulty):
        if "stats" not in self.data:
            self.data["stats"] = {}
        if difficulty.name not in self.data["stats"]:
            self.data["stats"][difficulty.name] = {
                "wins": 0,
                "total_games": 0,
                "best_combo": 0
            }
        self.data["stats"][difficulty.name]["wins"] = \
            self.data["stats"][difficulty.name].get("wins", 0) + 1
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except:
            pass


class ParticleEffect:
    def __init__(self, x, y, color, count=8):
        self.particles = []
        for _ in range(count):
            angle = random.uniform(0, 6.28)
            speed = random.uniform(2, 5)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": speed * math.cos(angle),
                "vy": speed * math.sin(angle),
                "color": color,
                "life": 1.0
            })
    
    def update(self):
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 0.05
    
    def draw(self, screen):
        for p in self.particles:
            if p["life"] > 0:
                pass
    
    def is_dead(self):
        return all(p["life"] <= 0 for p in self.particles)


class FloatingScore:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 1.0
        self.start_y = y
    
    def update(self):
        self.y -= 1.5
        self.life -= 0.02
    
    def draw(self, screen, font):
        pass
    
    def is_dead(self):
        return self.life <= 0
