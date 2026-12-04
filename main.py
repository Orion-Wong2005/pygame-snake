import pygame
import sys
import os
from settings import *
from game_objects import Snake, Item, Leaderboard, ParticleEffect, FloatingScore
from assets import AssetManager
from ui import UIManager
from input_handler import setup_input_system


class Game:
    def __init__(self):
        setup_input_system()
        
        pygame.init()
        pygame.mixer.init()
        
        self.base_dir = os.path.dirname(__file__)
        self.font_dir = os.path.join(self.base_dir, "fonts")
        
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("贪吃蛇")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = "MENU"
        self.difficulty = Difficulty.NORMAL
        self.leaderboard = Leaderboard(LEADERBOARD_FILE)
        self.is_win = False
        self.combo = 0
        self.combo_timer = 0
        self.particles = []
        self.floating_scores = []
        
        self.snake = None
        self.item = None
        self.score = 0
        self.fps = 60
        self.base_logic_fps = 0
        self.last_update_time = 0
        
        self.assets = AssetManager(self.base_dir)
        self.assets.load_fonts()
        self.assets.load_sounds()
        self.assets.load_images()
        
        self.ui = UIManager(self.screen, self.assets)
    
    def _show_ready_screen(self):
        self.state = "READY"
    
    def _new_game(self):
        self.assets.stop_menu_music()
        self.snake = Snake()
        self.item = Item(self.snake.body, self.difficulty, self.score)
        self.score = 0
        self.combo = 0
        self.combo_timer = 0
        self.particles = []
        self.floating_scores = []
        self.state = "PLAYING"
        difficulty_settings = DIFFICULTY_SETTINGS[self.difficulty]
        self.base_logic_fps = difficulty_settings["fps"]
        self.last_update_time = pygame.time.get_ticks()
    
    def _update_game(self):
        current_time = pygame.time.get_ticks()
        logic_interval = 1000 // max(1, self.base_logic_fps)
        
        if current_time - self.last_update_time < logic_interval:
            return
        
        self.last_update_time = current_time
        
        self.snake.update_status()
        self.snake.move()
        
        if self.combo > 0:
            if current_time - self.combo_timer > 3000:
                self.combo = 0
        
        if self.snake.body[0] == self.item.position:
            self.combo += 1
            self.combo_timer = current_time
            
            combo_bonus = min(self.combo, 10)
            base_score = self.item.properties["score"]
            combo_score = base_score * combo_bonus
            self.score += int(combo_score)
            
            item_x = self.item.position[0] * GRID_SIZE + GRID_SIZE // 2
            item_y = self.item.position[1] * GRID_SIZE + GRID_SIZE // 2
            particle_color = self.item.properties["color"]
            self.particles.append(ParticleEffect(item_x, item_y, particle_color, 10))
            
            score_text = f"+{int(combo_score)}"
            if self.combo > 1:
                score_text += f" (x{self.combo})"
            self.floating_scores.append(FloatingScore(item_x - 20, item_y - 10, score_text, YELLOW))
            
            self.snake.grow()
            
            if self.item.type == ItemType.SPEED_BOOST:
                self.snake.apply_speed_boost(self.item.properties["duration"])
                self.assets.play_sound("pu")
            elif self.item.type == ItemType.WALL_PASS:
                self.snake.apply_wall_pass(self.item.properties["duration"])
                self.assets.play_sound("pu")
            elif self.item.type == ItemType.SHIELD:
                self.snake.apply_shield(self.item.properties["duration"])
                self.assets.play_sound("pu")
            else:
                self.assets.play_sound("eat")
            
            self.item.respawn(self.snake.body, self.score)
        
        difficulty_settings = DIFFICULTY_SETTINGS[self.difficulty]
        if difficulty_settings["is_endless"]:
            speed_level = self.score // 50
            speed_increase = int(speed_level * difficulty_settings["speed_increase_per_50"])
            self.base_logic_fps = min(
                difficulty_settings["fps"] + speed_increase,
                difficulty_settings["max_fps"]
            )
        else:
            self.base_logic_fps = int(difficulty_settings["fps"] * (1.5 if self.snake.has_speed_boost else 1))
        
        self.particles = [p for p in self.particles if not p.is_dead()]
        for p in self.particles:
            p.update()
        
        self.floating_scores = [f for f in self.floating_scores if not f.is_dead()]
        for f in self.floating_scores:
            f.update()
        
        if self.snake.check_collision():
            self.state = "END"
            self.is_win = False
            self.assets.play_sound("go")
            self.leaderboard.save(self.difficulty, self.score, self.combo)
        
        if not difficulty_settings["is_endless"] and self.score >= WIN_SCORE:
            self.state = "END"
            self.is_win = True
            self.assets.play_sound("win")
            self.leaderboard.save(self.difficulty, self.score, self.combo)
            self.leaderboard.record_win(self.difficulty)
    
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEMOTION:
                self.ui.update_hover(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self._handle_click(event.pos)
            elif event.type == pygame.MOUSEWHEEL:
                if self.state == "HELP":
                    self.ui.scroll_offset = max(0, min(self.ui.max_scroll, self.ui.scroll_offset - event.y * self.ui.scroll_speed))
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
    
    def _handle_click(self, pos):
        all_buttons = []
        if self.state == "MENU":
            all_buttons = self.ui.menu_buttons
        elif self.state == "DIFF":
            all_buttons = self.ui.diff_buttons
        elif self.state == "READY":
            all_buttons = self.ui.ready_buttons
        elif self.state == "PLAYING":
            all_buttons = self.ui.game_buttons
        elif self.state == "PAUSE":
            all_buttons = self.ui.pause_buttons
        elif self.state == "END":
            all_buttons = self.ui.end_buttons
        elif self.state == "LB":
            all_buttons = self.ui.lb_buttons
        elif self.state == "HELP":
            all_buttons = self.ui.help_buttons
        
        for btn in all_buttons:
            if btn["rect"].collidepoint(pos):
                if "action" in btn:
                    if callable(btn["action"]):
                        btn["action"]()
                    elif isinstance(btn["action"], Difficulty):
                        self.difficulty = btn["action"]
                        self.assets.play_sound("clk")
                        self._show_ready_screen()
                elif btn.get("text") == "返回菜单":
                    self.state = "MENU"
                    self.assets.start_menu_music()
                elif btn.get("text") == "暂停":
                    self.assets.play_sound("clk")
                    self.state = "PAUSE"
                elif btn.get("text") == "R: 再来一局":
                    self._new_game()
                elif btn.get("text") == "M: 主菜单":
                    self.state = "MENU"
                    self.assets.start_menu_music()
                elif btn.get("text") == "Q: 退出":
                    self.running = False
                return
    
    def _handle_keydown(self, key):
        if self.state == "MENU":
            self._handle_menu_keydown(key)
        elif self.state == "DIFF":
            self._handle_diff_keydown(key)
        elif self.state == "READY":
            if key == pygame.K_ESCAPE:
                self.state = "DIFF"
            else:
                self._new_game()
        elif self.state == "PLAYING":
            self._handle_playing_keydown(key)
        elif self.state == "PAUSE":
            self._handle_pause_keydown(key)
        elif self.state == "END":
            self._handle_end_keydown(key)
        elif self.state == "LB":
            if key == pygame.K_ESCAPE:
                self.state = "MENU"
        elif self.state == "HELP":
            if key == pygame.K_ESCAPE:
                self.state = "MENU"
            elif key == pygame.K_UP:
                self.ui.scroll_offset = max(0, self.ui.scroll_offset - self.ui.scroll_speed)
            elif key == pygame.K_DOWN:
                self.ui.scroll_offset = min(self.ui.max_scroll, self.ui.scroll_offset + self.ui.scroll_speed)
    
    def _handle_menu_keydown(self, key):
        if key == pygame.K_1 or key == pygame.K_KP1 or key == pygame.K_RETURN:
            self._new_game()
        elif key == pygame.K_2 or key == pygame.K_KP2:
            self.assets.play_sound("clk")
            self.state = "DIFF"
        elif key == pygame.K_3 or key == pygame.K_KP3:
            self.assets.play_sound("clk")
            self.state = "LB"
        elif key in [pygame.K_4, pygame.K_KP4, pygame.K_h]:
            self.assets.play_sound("clk")
            self.state = "HELP"
        elif key in [pygame.K_5, pygame.K_KP5, pygame.K_m]:
            feedback_text = self.assets.toggle_mute()
            self.assets.feedback_text = feedback_text
            self.assets.feedback_timer = pygame.time.get_ticks()
        elif key in [pygame.K_6, pygame.K_KP6, pygame.K_q, pygame.K_ESCAPE]:
            self.running = False
    
    def _handle_diff_keydown(self, key):
        if key in [pygame.K_ESCAPE, pygame.K_q]:
            self.state = "MENU"
        elif key in [pygame.K_1, pygame.K_KP1]:
            self.difficulty = Difficulty.EASY
            self.assets.play_sound("clk")
            self._new_game()
        elif key in [pygame.K_2, pygame.K_KP2]:
            self.difficulty = Difficulty.NORMAL
            self.assets.play_sound("clk")
            self._new_game()
        elif key in [pygame.K_3, pygame.K_KP3]:
            self.difficulty = Difficulty.HARD
            self.assets.play_sound("clk")
            self._new_game()
        elif key in [pygame.K_4, pygame.K_KP4]:
            self.difficulty = Difficulty.ENDLESS_EASY
            self.assets.play_sound("clk")
            self._new_game()
        elif key in [pygame.K_5, pygame.K_KP5]:
            self.difficulty = Difficulty.ENDLESS_HARD
            self.assets.play_sound("clk")
            self._new_game()
    
    def _handle_playing_keydown(self, key):
        current_dir = self.snake.direction
        if key == pygame.K_UP and current_dir != (0, 1):
            self.snake.change_direction((0, -1))
        elif key == pygame.K_DOWN and current_dir != (0, -1):
            self.snake.change_direction((0, 1))
        elif key == pygame.K_LEFT and current_dir != (1, 0):
            self.snake.change_direction((-1, 0))
        elif key == pygame.K_RIGHT and current_dir != (-1, 0):
            self.snake.change_direction((1, 0))
        elif key in [pygame.K_p, pygame.K_ESCAPE]:
            self.assets.play_sound("clk")
            self.state = "PAUSE"
        elif key == pygame.K_m:
            feedback_text = self.assets.toggle_mute()
            self.assets.feedback_text = feedback_text
            self.assets.feedback_timer = pygame.time.get_ticks()
    
    def _handle_pause_keydown(self, key):
        if key in [pygame.K_p, pygame.K_ESCAPE]:
            self.assets.play_sound("clk")
            self.state = "PLAYING"
            self.last_update_time = pygame.time.get_ticks()
    
    def _handle_end_keydown(self, key):
        if key == pygame.K_r:
            self._new_game()
        elif key == pygame.K_m:
            self.state = "MENU"
            self.assets.start_menu_music()
        elif key in [pygame.K_q, pygame.K_ESCAPE]:
            self.running = False
    
    def _render(self):
        if self.state == "MENU":
            self._draw_menu()
        elif self.state == "DIFF":
            self.ui.draw_difficulty(self.difficulty)
        elif self.state == "READY":
            self._draw_ready_screen()
        elif self.state == "LB":
            self.ui.draw_leaderboard(self.leaderboard)
        elif self.state == "HELP":
            self.ui.draw_help()
        elif self.state == "PLAYING":
            self.ui.draw_playing(self.snake, self.item, self.particles, self.floating_scores, 
                              self.score, self.difficulty, self.combo, self.leaderboard)
        elif self.state == "PAUSE":
            self.ui.draw_pause(self.snake, self.item, self.particles, self.floating_scores, 
                             self.score, self.difficulty, self.combo, self.leaderboard)
        elif self.state == "END":
            self.ui.draw_end(self.is_win, self.score, self.difficulty, 
                           self.snake, self.item, self.particles, self.floating_scores, 
                           self.combo, self.leaderboard)
            self._draw_end_buttons()
    
    def _draw_menu(self):
        self.ui.draw_menu(self.assets.feedback_text)
        
        menu_items = [
            ("1. 开始游戏 (Enter / 1)", lambda: self._new_game(), 240),
            ("2. 选择难度 (2)", lambda: setattr(self, 'state', "DIFF"), 295),
            ("3. 查看排行榜 (3)", lambda: setattr(self, 'state', "LB"), 350),
            ("4. 游戏说明 (4 / H)", lambda: setattr(self, 'state', "HELP"), 405),
            ("5. 静音切换 (M)", lambda: self._toggle_mute_ui(), 460),
            ("6. 退出游戏 (Q / ESC)", lambda: setattr(self, 'running', False), 515),
        ]
        
        self.ui.draw_menu_items(menu_items, self)
    
    def _draw_ready_screen(self):
        self.ui._draw_background()
        self.ui.ready_buttons = []
        
        difficulty_settings = DIFFICULTY_SETTINGS[self.difficulty]
        mode_name = difficulty_settings.get("name", "未知模式")
        
        # 标题
        title_text = self.assets.lf.render("游戏即将开始", True, DARK_GREEN)
        title_rect = title_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        self.screen.blit(title_text, title_rect)
        
        # 难度信息
        mode_text = self.assets.mf.render(f"难度: {mode_name}", True, BLACK)
        mode_rect = mode_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 20))
        self.screen.blit(mode_text, mode_rect)
        
        if difficulty_settings.get("is_endless"):
            fps_text = self.assets.sf.render(f"初始速度: {difficulty_settings['fps']} FPS", True, DARK_GRAY)
        else:
            fps_text = self.assets.sf.render(f"速度: {difficulty_settings['fps']} FPS  目标: 300分", True, DARK_GRAY)
        fps_rect = fps_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
        self.screen.blit(fps_text, fps_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        
        # 开始按钮
        start_btn_rect = pygame.Rect(WIDTH//2-80, HEIGHT//2 + 70, 160, 45)
        is_hovered = start_btn_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            btn_surf = pygame.Surface((start_btn_rect.width, start_btn_rect.height), pygame.SRCALPHA)
            btn_surf.fill((34, 139, 34, 80))
            self.screen.blit(btn_surf, start_btn_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, start_btn_rect, 3, border_radius=10)
            start_text = self.assets.mf.render("开始游戏", True, DARK_GREEN)
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, start_btn_rect, 2, border_radius=10)
            start_text = self.assets.mf.render("开始游戏", True, DARK_GRAY)
        
        start_text_rect = start_text.get_rect(center=start_btn_rect.center)
        self.screen.blit(start_text, start_text_rect)
        
        self.ui.ready_buttons.append({
            "rect": start_btn_rect,
            "action": lambda: self._new_game()
        })
        
        # 返回按钮
        back_btn_rect = pygame.Rect(WIDTH//2-80, HEIGHT//2 + 130, 160, 40)
        is_hovered = back_btn_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            btn_surf = pygame.Surface((back_btn_rect.width, back_btn_rect.height), pygame.SRCALPHA)
            btn_surf.fill((34, 139, 34, 60))
            self.screen.blit(btn_surf, back_btn_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, back_btn_rect, 3, border_radius=8)
            back_text = self.assets.sf.render("返回", True, DARK_GREEN)
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, back_btn_rect, 2, border_radius=8)
            back_text = self.assets.sf.render("返回", True, DARK_GRAY)
        
        back_text_rect = back_text.get_rect(center=back_btn_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.ui.ready_buttons.append({
            "rect": back_btn_rect,
            "action": lambda: setattr(self, 'state', 'DIFF')
        })
        
        pygame.display.flip()
    
    def _toggle_mute_ui(self):
        feedback_text = self.assets.toggle_mute()
        self.assets.feedback_text = feedback_text
        self.assets.feedback_timer = pygame.time.get_ticks()
    
    def _draw_end_buttons(self):
        options = [
            ("R: 再来一局", GREEN, HEIGHT//2 + 50),
            ("M: 主菜单", WHITE, HEIGHT//2 + 95),
            ("Q: 退出", WHITE, HEIGHT//2 + 140),
        ]
        self.ui.draw_end_buttons(options)
    
    def run(self):
        while self.running:
            self.assets.update_feedback()
            self._handle_events()
            
            if self.state == "PLAYING":
                self._update_game()
            
            self._render()
            self.clock.tick(self.fps)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
