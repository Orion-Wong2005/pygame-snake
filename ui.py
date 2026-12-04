import pygame
from settings import *
from game_objects import Difficulty, DIFFICULTY_SETTINGS, WIN_SCORE


class UIManager:
    """UI管理器：负责所有界面绘制"""
    
    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets
        
        # 按钮列表
        self.menu_buttons = []
        self.diff_buttons = []
        self.game_buttons = []
        self.end_buttons = []
        self.lb_buttons = []
        self.help_buttons = []
        self.ready_buttons = []
        self.pause_buttons = []
        self.hovered_button = None
        
        # 滚动相关
        self.scroll_offset = 0
        self.max_scroll = 0
        self.scroll_speed = 30
    
    def _draw_background(self):
        """绘制背景图片（所有非游戏页面通用）"""
        if self.assets.menu_background:
            self.screen.blit(self.assets.menu_background, (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(overlay, (180, 180, 180, 200), overlay.get_rect())
            self.screen.blit(overlay, (0, 0))
        else:
            self.screen.fill(BG_COLOR)
    
    def draw_menu(self, feedback_text=""):
        """绘制主菜单"""
        self._draw_background()
        
        # 绘制装饰性背景元素（仅在没有背景图片时显示）
        if not self.assets.menu_background:
            for i in range(5):
                alpha = 30 - i * 5
                try:
                    rect = pygame.Rect(
                        WIDTH//2 - (300 - i * 30),
                        100 - i * 10,
                        (600 - i * 60),
                        400 + i * 20
                    )
                    surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                    pygame.draw.rect(surf, (144, 238, 144, alpha), surf.get_rect(), border_radius=15)
                    self.screen.blit(surf, rect)
                except:
                    pass
        
        # 标题（白色背景下用深色）
        title_shadow = self.assets.lf.render("贪吃蛇", True, (200, 200, 200))
        title_shadow_rect = title_shadow.get_rect(center=(WIDTH//2+2, 132))
        self.screen.blit(title_shadow, title_shadow_rect)
        
        title = self.assets.lf.render("贪吃蛇", True, DARK_GREEN)
        title_rect = title.get_rect(center=(WIDTH//2, 135))
        self.screen.blit(title, title_rect)
        
        # 副标题（白色背景下用深灰色）
        sub_title = self.assets.sf.render("经典玩法 + 无尽挑战 + 连击系统", True, DARK_GRAY)
        sub_title_rect = sub_title.get_rect(center=(WIDTH//2, 185))
        self.screen.blit(sub_title, sub_title_rect)
        
        # 菜单选项回调需要绑定到game实例
        # 这里只绘制按钮，回调由外部设置
        self.menu_buttons = []
        
        # 显示反馈提示
        if feedback_text:
            feedback_surf = self.assets.mf.render(feedback_text, True, DARK_GREEN)
            feedback_rect = feedback_surf.get_rect(center=(WIDTH//2, 215))
            
            bg_rect = feedback_rect.inflate(40, 20)
            btn_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            btn_surf.fill((255, 255, 255, 200))
            self.screen.blit(btn_surf, bg_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, bg_rect, 2, border_radius=10)
            
            self.screen.blit(feedback_surf, feedback_rect)
        
        # 提示信息
        hint = self.assets.tf.render("数字键 1-6 或 鼠标点击操作", True, DARK_GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT-60))
        self.screen.blit(hint, hint_rect)
        
        # 页脚
        footer = self.assets.tf.render("By Python游戏爱好者 | 2026", True, DARK_GRAY)
        footer_rect = footer.get_rect(center=(WIDTH//2, HEIGHT-30))
        self.screen.blit(footer, footer_rect)
    
    def draw_menu_items(self, menu_items, game_instance):
        """绘制菜单项（必须在draw_menu之后调用）"""
        self.menu_buttons = []
        mouse_pos = pygame.mouse.get_pos()
        
        for idx, (text, action, y) in enumerate(menu_items):
            text_surf = self.assets.mf.render(text, True, BLACK)
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            btn_rect = pygame.Rect(text_rect.left - 20, text_rect.top - 5, text_rect.width + 40, text_rect.height + 10)
            
            btn_action = lambda a=action: a()
            
            is_hovered = btn_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                btn_surf = pygame.Surface((btn_rect.width, btn_rect.height), pygame.SRCALPHA)
                btn_surf.fill((0, 200, 0, 50))
                self.screen.blit(btn_surf, btn_rect.topleft)
                pygame.draw.rect(self.screen, GREEN, btn_rect, 3, border_radius=8)
                text_surf = self.assets.mf.render(text, True, GREEN)
            else:
                text_surf = self.assets.mf.render(text, True, BLACK)
            
            self.menu_buttons.append({
                "rect": btn_rect,
                "action": btn_action,
                "text": text
            })
            
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            self.screen.blit(text_surf, text_rect)
        
        pygame.display.flip()
    
    def draw_difficulty(self, current_difficulty):
        """绘制难度选择界面"""
        self._draw_background()
        
        # 装饰性标题区域
        header_rect = pygame.Rect(WIDTH//2-200, 30, 400, 70)
        header_surf = pygame.Surface((header_rect.width, header_rect.height), pygame.SRCALPHA)
        header_surf.fill((34, 139, 34, 25))
        self.screen.blit(header_surf, header_rect.topleft)
        pygame.draw.rect(self.screen, GREEN, header_rect, 2, border_radius=10)
        
        title = self.assets.lf.render("选择难度", True, DARK_GREEN)
        title_rect = title.get_rect(center=(WIDTH//2, 65))
        self.screen.blit(title, title_rect)
        
        difficulty_list = list(Difficulty)
        self.diff_buttons = []
        mouse_pos = pygame.mouse.get_pos()
        y = 160
        
        for idx, difficulty in enumerate(difficulty_list):
            settings = DIFFICULTY_SETTINGS.get(difficulty, {})
            is_selected = difficulty == current_difficulty
            color = DARK_GREEN if is_selected else BLACK
            
            name = settings.get("name", f"难度 {idx+1}")
            fps = settings.get("fps", 0)
            is_endless = settings.get("is_endless", False)
            
            if is_endless:
                text = f"{idx+1}. {name}  (无上限，越玩越快)"
            else:
                text = f"{idx+1}. {name}  (FPS: {fps}, 目标: {WIN_SCORE}分)"
            
            text_surf = self.assets.mf.render(text, True, color)
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            btn_rect = pygame.Rect(WIDTH//2-220, y-25, 440, 55)
            
            is_hovered = btn_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                bg_rect = pygame.Rect(WIDTH//2-220, y-25, 440, 55)
                btn_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
                btn_surf.fill((34, 139, 34, 50))
                self.screen.blit(btn_surf, bg_rect.topleft)
                pygame.draw.rect(self.screen, GREEN, bg_rect, 3, border_radius=10)
                text_surf = self.assets.mf.render(text, True, DARK_GREEN)
            elif is_selected:
                bg_rect = pygame.Rect(WIDTH//2-220, y-25, 440, 55)
                pygame.draw.rect(self.screen, (144, 238, 144, 80), bg_rect, border_radius=10)
            
            self.diff_buttons.append({
                "rect": btn_rect,
                "action": difficulty,
                "text": text
            })
            
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            self.screen.blit(text_surf, text_rect)
            
            y += 65
        
        # 返回按钮
        back_rect = pygame.Rect(WIDTH//2-100, HEIGHT-120, 200, 45)
        is_hovered = back_rect.collidepoint(mouse_pos)
        if is_hovered:
            btn_surf = pygame.Surface((back_rect.width, back_rect.height), pygame.SRCALPHA)
            btn_surf.fill((34, 139, 34, 60))
            self.screen.blit(btn_surf, back_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, back_rect, 3, border_radius=8)
            back_text = self.assets.mf.render("返回菜单", True, DARK_GREEN)
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, back_rect, 2, border_radius=8)
            back_text = self.assets.mf.render("返回菜单", True, DARK_GRAY)
        
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.diff_buttons.append({
            "rect": back_rect,
            "text": "返回菜单"
        })
        
        hint = self.assets.sf.render("点击难度开始游戏  |  ESC 返回", True, DARK_GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT-50))
        self.screen.blit(hint, hint_rect)
        
        pygame.display.flip()
    
    def draw_leaderboard(self, leaderboard):
        """绘制排行榜"""
        self._draw_background()
        
        # 装饰性标题区域
        header_rect = pygame.Rect(WIDTH//2-180, 20, 360, 60)
        header_surf = pygame.Surface((header_rect.width, header_rect.height), pygame.SRCALPHA)
        header_surf.fill((34, 139, 34, 25))
        self.screen.blit(header_surf, header_rect.topleft)
        pygame.draw.rect(self.screen, GREEN, header_rect, 2, border_radius=10)
        
        title = self.assets.lf.render("本地排行榜", True, DARK_GREEN)
        title_rect = title.get_rect(center=(WIDTH//2, 50))
        self.screen.blit(title, title_rect)
        
        # 各难度最高分和统计数据
        difficulty_list = list(Difficulty)
        y = 90
        box_height = 70
        box_spacing = 10
        max_y = HEIGHT - 120
        
        for difficulty in difficulty_list:
            if y + box_height > max_y:
                break
                
            settings = DIFFICULTY_SETTINGS.get(difficulty, {})
            name = settings.get("name", f"难度 {difficulty.value}")
            is_endless = settings.get("is_endless", False)
            
            try:
                high_score = int(leaderboard.get_high(difficulty))
            except (ValueError, TypeError):
                high_score = 0
            
            stats = leaderboard.get_stats(difficulty)
            wins = stats.get("wins", 0)
            total_games = stats.get("total_games", 0)
            best_combo = stats.get("best_combo", 0)
            
            box_rect = pygame.Rect(WIDTH//2-280, y, 560, box_height)
            
            pygame.draw.rect(self.screen, (220, 235, 220), box_rect, border_radius=8)
            pygame.draw.rect(self.screen, GREEN, box_rect, 2, border_radius=8)
            
            # 第一行：难度名称（左对齐）
            name_text = self.assets.mf.render(name, True, DARK_GREEN)
            name_rect = name_text.get_rect(midleft=(WIDTH//2-260, y + box_height//2 - 5))
            self.screen.blit(name_text, name_rect)
            
            # 第一行：最高分（右对齐）
            score_text = self.assets.sf.render(f"{high_score}", True, BLACK)
            score_rect = score_text.get_rect(midright=(WIDTH//2+260, y + box_height//2 - 5))
            self.screen.blit(score_text, score_rect)
            
            # 第二行：游戏局数（左）
            games_text = f"游戏: {total_games}局"
            games_surf = self.assets.sf.render(games_text, True, BLACK)
            games_rect = games_surf.get_rect(midleft=(WIDTH//2-260, y + box_height//2 + 15))
            self.screen.blit(games_surf, games_rect)
            
            # 第二行：通关次数（中）
            if not is_endless and wins > 0:
                wins_text = f"通关: {wins}次"
                wins_surf = self.assets.sf.render(wins_text, True, DARK_GREEN)
                wins_rect = wins_surf.get_rect(midleft=(WIDTH//2-50, y + box_height//2 + 15))
                self.screen.blit(wins_surf, wins_rect)
            
            # 第二行：最高连击（右）
            combo_text = f"最高连击: {best_combo}"
            combo_surf = self.assets.tf.render(combo_text, True, DARK_GRAY)
            combo_rect = combo_surf.get_rect(midright=(WIDTH//2+260, y + box_height//2 + 15))
            self.screen.blit(combo_surf, combo_rect)
            
            y += box_height + box_spacing
        
        self.lb_buttons = []
        
        # 返回按钮（在屏幕底部）
        back_rect = pygame.Rect(WIDTH//2-60, HEIGHT-70, 120, 45)
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = back_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            btn_surf = pygame.Surface((back_rect.width, back_rect.height), pygame.SRCALPHA)
            btn_surf.fill((34, 139, 34, 60))
            self.screen.blit(btn_surf, back_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, back_rect, 3, border_radius=8)
            back_text = self.assets.mf.render("返回", True, DARK_GREEN)
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, back_rect, 2, border_radius=8)
            back_text = self.assets.mf.render("返回", True, DARK_GRAY)
        
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.lb_buttons.append({
            "rect": back_rect,
            "text": "返回菜单"
        })
        
        pygame.display.flip()
    
    def draw_help(self):
        """绘制帮助说明界面"""
        self._draw_background()
        
        all_sections = []
        controls = [
            ("【控制方式】", "header"),
            ("↑ / W - 向上移动", "normal"),
            ("↓ / S - 向下移动", "normal"),
            ("← / A - 向左移动", "normal"),
            ("→ / D - 向右移动", "normal"),
            ("P / ESC - 暂停游戏", "normal"),
            ("M - 切换静音", "normal"),
            ("", "spacing"),
        ]
        all_sections.extend(controls)
        items = [
            ("【道具系统】", "header"),
            ("红色 - 普通食物 (+10分)", "normal"),
            ("黄色 - 闪电加速 (速度x1.5)", "normal"),
            ("青色 - 穿墙术 (可穿边界)", "normal"),
            ("紫色 - 无敌护盾 (抵消一次碰撞)", "normal"),
            ("", "spacing"),
        ]
        all_sections.extend(items)
        modes = [
            ("【游戏模式】", "header"),
            ("挑战模式 - 达到300分即可通关", "normal"),
            ("无尽模式 - 分数无上限，速度递增", "normal"),
            ("", "spacing"),
        ]
        all_sections.extend(modes)
        combo = [
            ("【连击系统】", "header"),
            ("连续吃到食物会累积连击，3秒内未进食连击归零", "normal"),
            ("连击越高，额外分数加成越多！", "highlight"),
            ("", "spacing"),
        ]
        all_sections.extend(combo)
        tips = [
            ("【高级技巧】", "header"),
            ("• 使用穿墙术可以穿越边界快速移动", "normal"),
            ("• 加速道具适合快速吃到多个食物", "normal"),
            ("• 护盾可以抵消一次碰撞，适合新手", "normal"),
            ("• 保持蛇的长度可以获得更高连击", "normal"),
            ("• 无尽模式越后期速度越快，要提前规划路线", "normal"),
            ("", "spacing"),
        ]
        all_sections.extend(tips)
        tips2 = [
            ("【小贴士】", "header"),
            ("• 排行榜记录了每个难度的最高分和统计数据", "normal"),
            ("• 游戏支持鼠标点击操作所有按钮", "normal"),
            ("• 使用鼠标滚轮可以滚动阅读说明", "normal"),
        ]
        all_sections.extend(tips2)
        
        # 计算总高度
        total_height = len(all_sections) * 35 + 100
        self.max_scroll = max(0, total_height - HEIGHT + 150)
        self.scroll_offset = min(self.scroll_offset, self.max_scroll)
        
        content_height = total_height + 50
        content_surf = pygame.Surface((WIDTH, content_height), pygame.SRCALPHA)
        content_surf.fill((BG_COLOR[0], BG_COLOR[1], BG_COLOR[2], 255))
        
        # 装饰性标题区域
        header_rect = pygame.Rect(WIDTH//2-150, 15, 300, 50)
        header_surf = pygame.Surface((header_rect.width, header_rect.height), pygame.SRCALPHA)
        header_surf.fill((34, 139, 34, 25))
        self.screen.blit(header_surf, header_rect.topleft)
        pygame.draw.rect(self.screen, GREEN, header_rect, 2, border_radius=10)
        
        title = self.assets.lf.render("游戏说明", True, DARK_GREEN)
        title_rect = title.get_rect(center=(WIDTH//2, 40))
        content_surf.blit(title, title_rect)
        
        y = 120
        for text, style in all_sections:
            if style == "spacing":
                y += 20
                continue
            elif style == "header":
                text_surf = self.assets.sf.render(text, True, DARK_GREEN)
            elif style == "highlight":
                text_surf = self.assets.sf.render(text, True, GREEN)
            else:
                text_surf = self.assets.sf.render(text, True, BLACK)
            
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            content_surf.blit(text_surf, text_rect)
            y += 35
        
        self.screen.blit(content_surf, (0, -self.scroll_offset))
        
        if self.max_scroll > 0:
            scrollbar_height = HEIGHT - 200
            scrollbar_y = 100
            scrollbar_width = 8
            scrollbar_x = WIDTH - 30
            pygame.draw.rect(self.screen, (50, 50, 50), (scrollbar_x, scrollbar_y, scrollbar_width, scrollbar_height), border_radius=4)
            
            scroll_ratio = self.scroll_offset / self.max_scroll
            slider_height = max(30, int(scrollbar_height * (HEIGHT / (total_height + 50))))
            slider_y = scrollbar_y + int((scrollbar_height - slider_height) * scroll_ratio)
            
            pygame.draw.rect(self.screen, GREEN, (scrollbar_x, slider_y, scrollbar_width, slider_height), border_radius=4)
        
        self.help_buttons = []
        
        back_rect = pygame.Rect(15, HEIGHT//2-25, 120, 50)
        
        is_hovered = self.hovered_button and self.hovered_button.get("rect") == back_rect
        
        if is_hovered:
            btn_surf = pygame.Surface((back_rect.width, back_rect.height), pygame.SRCALPHA)
            btn_surf.fill((200, 200, 200, 40))
            self.screen.blit(btn_surf, back_rect.topleft)
            pygame.draw.rect(self.screen, BLACK, back_rect, 2, border_radius=8)
            back_text = self.assets.mf.render("← 返回", True, BLACK)
        else:
            pygame.draw.rect(self.screen, GRAY, back_rect, 2, border_radius=8)
            back_text = self.assets.mf.render("← 返回", True, DARK_GRAY)
        
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.help_buttons.append({
            "rect": back_rect,
            "text": "返回菜单"
        })
        
        if self.max_scroll > 0:
            hint_text = "滚轮/↑↓滚动 | ESC返回"
        else:
            hint_text = "ESC 返回"
        
        hint = self.assets.tf.render(hint_text, True, DARK_GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - 20))
        self.screen.blit(hint, hint_rect)
        
        pygame.display.flip()
    
    def draw_grid(self):
        """绘制网格背景"""
        grid_height_pixels = GRID_HEIGHT * GRID_SIZE
        for x in range(0, WIDTH+1, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_LINE_COLOR, (x, 0), (x, grid_height_pixels))
        for y in range(0, grid_height_pixels+1, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_LINE_COLOR, (0, y), (WIDTH, y))
    
    def draw_ui(self, score, difficulty, combo, snake, leaderboard):
        """绘制游戏UI"""
        ui_bar_y = GRID_HEIGHT * GRID_SIZE
        ui_bar_rect = pygame.Rect(0, ui_bar_y, WIDTH, 100)
        pygame.draw.rect(self.screen, UI_BAR_COLOR, ui_bar_rect)
        pygame.draw.line(self.screen, GRAY, (0, ui_bar_y), (WIDTH, ui_bar_y), 2)
        
        high_score = leaderboard.get_high(difficulty)
        score_text = self.assets.sf.render(f"分数: {score}  |  最高分: {high_score}", True, BLACK)
        self.screen.blit(score_text, (20, ui_bar_y + 15))
        
        difficulty_settings = DIFFICULTY_SETTINGS[difficulty]
        if difficulty_settings["is_endless"]:
            speed_level = score // 50
            mode_text = self.assets.sf.render(
                f"模式: {difficulty_settings['name']}  |  速度等级: {speed_level}",
                True, DARK_GREEN
            )
        else:
            mode_text = self.assets.sf.render(
                f"难度: {difficulty_settings['name']}  |  目标: {WIN_SCORE}分",
                True, DARK_GREEN
            )
        self.screen.blit(mode_text, (20, ui_bar_y + 45))
        
        if combo > 1:
            combo_text = f"连击 x{combo} ({min(combo, 10)}倍加成)"
            combo_color = GREEN if combo < 5 else ORANGE
            combo_surf = self.assets.sf.render(combo_text, True, combo_color)
            combo_rect = combo_surf.get_rect(center=(WIDTH//2, ui_bar_y + 75))
            self.screen.blit(combo_surf, combo_rect)
        
        status_y = ui_bar_y + 15
        if snake.has_shield:
            shield_text = self.assets.sf.render("护盾", True, PURPLE)
            self.screen.blit(shield_text, (WIDTH-120, status_y))
            status_y += 25
        if snake.has_speed_boost:
            speed_text = self.assets.sf.render("加速", True, ORANGE)
            self.screen.blit(speed_text, (WIDTH-120, status_y))
            status_y += 25
        if snake.has_wall_pass:
            wall_text = self.assets.sf.render("穿墙", True, CYAN)
            self.screen.blit(wall_text, (WIDTH-120, status_y))
        
        op_hint = self.assets.sf.render("P:暂停 | M:静音", True, DARK_GRAY)
        self.screen.blit(op_hint, (WIDTH-180, ui_bar_y + 70))
    
    def _draw_game_scene(self, snake, item, particles, floating_scores, score, difficulty, combo, leaderboard):
        """绘制游戏场景（不刷新屏幕，供其他方法调用）"""
        self.screen.fill(BG_COLOR)
        self.draw_grid()
        snake.draw(self.screen)
        item.draw(self.screen)
        
        for p in particles:
            p.draw(self.screen)
        
        for f in floating_scores:
            f.draw(self.screen, self.assets.sf)
        
        self.draw_ui(score, difficulty, combo, snake, leaderboard)
    
    def draw_playing(self, snake, item, particles, floating_scores, score, difficulty, combo, leaderboard):
        """绘制游戏进行中界面"""
        self._draw_game_scene(snake, item, particles, floating_scores, score, difficulty, combo, leaderboard)
        
        pause_btn_rect = pygame.Rect(WIDTH-80, 10, 70, 35)
        is_hovered = self.hovered_button and self.hovered_button.get("text") == "暂停"
        
        if is_hovered:
            btn_surf = pygame.Surface((pause_btn_rect.width, pause_btn_rect.height), pygame.SRCALPHA)
            btn_surf.fill((34, 139, 34, 80))
            self.screen.blit(btn_surf, pause_btn_rect.topleft)
            pygame.draw.rect(self.screen, GREEN, pause_btn_rect, 3, border_radius=5)
            pause_text = self.assets.sf.render("暂停", True, DARK_GREEN)
        else:
            pygame.draw.rect(self.screen, DARK_GRAY, pause_btn_rect, 2, border_radius=5)
            pause_text = self.assets.sf.render("暂停", True, DARK_GRAY)
        
        pause_text_rect = pause_text.get_rect(center=pause_btn_rect.center)
        self.screen.blit(pause_text, pause_text_rect)
        
        self.game_buttons = [{
            "rect": pause_btn_rect,
            "text": "暂停"
        }]
        
        pygame.display.flip()
    
    def draw_pause(self, snake, item, particles, floating_scores, score, difficulty, combo, leaderboard):
        """绘制暂停界面"""
        self._draw_game_scene(snake, item, particles, floating_scores, score, difficulty, combo, leaderboard)
        mask = pygame.Surface((WIDTH, HEIGHT))
        mask.set_alpha(150)
        mask.fill(BLACK)
        self.screen.blit(mask, (0,0))
        
        pause_text = self.assets.lf.render("游戏暂停", True, DARK_GREEN)
        pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2-30))
        self.screen.blit(pause_text, pause_rect)
        
        hint_text = self.assets.mf.render("按 P 或 ESC 继续", True, DARK_GRAY)
        hint_rect = hint_text.get_rect(center=(WIDTH//2, HEIGHT//2+40))
        self.screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()
    
    def draw_end(self, is_win, score, difficulty, snake, item, particles, floating_scores, combo, leaderboard):
        """绘制游戏结束界面"""
        self._draw_game_scene(snake, item, particles, floating_scores, score, difficulty, combo, leaderboard)
        mask = pygame.Surface((WIDTH, HEIGHT))
        mask.set_alpha(180)
        mask.fill(BLACK)
        self.screen.blit(mask, (0,0))
        
        if is_win:
            end_title = self.assets.lf.render("恭喜通关！", True, DARK_GREEN)
        else:
            difficulty_settings = DIFFICULTY_SETTINGS[difficulty]
            if difficulty_settings["is_endless"]:
                mode_name = difficulty_settings.get("name", "无尽模式")
                end_title = self.assets.lf.render(f"{mode_name} - 挑战结束", True, DARK_GREEN)
            else:
                end_title = self.assets.lf.render("游戏结束", True, DARK_GREEN)
        
        end_title_rect = end_title.get_rect(center=(WIDTH//2, HEIGHT//2-80))
        self.screen.blit(end_title, end_title_rect)
        
        current_high = leaderboard.get_high(difficulty)
        is_new_record = score > current_high
        score_text = f"最终分数: {score}"
        if is_new_record:
            score_text += " 新纪录！"
        if DIFFICULTY_SETTINGS[difficulty]["is_endless"]:
            speed_level = score // 50
            score_text += f"  |  最高速度等级: {speed_level}"
        
        score_surf = self.assets.mf.render(score_text, True, WHITE)
        score_rect = score_surf.get_rect(center=(WIDTH//2, HEIGHT//2-20))
        self.screen.blit(score_surf, score_rect)
    
    def draw_end_buttons(self, options):
        """绘制结束界面的操作按钮"""
        self.end_buttons = []
        mouse_pos = pygame.mouse.get_pos()
        
        for text, default_color, y in options:
            text_surf = self.assets.mf.render(text, True, default_color)
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            btn_rect = pygame.Rect(text_rect.left - 20, text_rect.top - 5, text_rect.width + 40, text_rect.height + 10)
            
            is_hovered = btn_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                btn_surf = pygame.Surface((btn_rect.width, btn_rect.height), pygame.SRCALPHA)
                btn_surf.fill((255, 255, 255, 30))
                self.screen.blit(btn_surf, btn_rect.topleft)
                pygame.draw.rect(self.screen, GREEN, btn_rect, 2, border_radius=8)
                text_surf = self.assets.mf.render(text, True, GREEN)
            else:
                text_surf = self.assets.mf.render(text, True, default_color)
            
            self.end_buttons.append({
                "rect": btn_rect,
                "text": text
            })
            
            text_rect = text_surf.get_rect(center=(WIDTH//2, y))
            self.screen.blit(text_surf, text_rect)
        
        pygame.display.flip()
    
    def update_hover(self, pos):
        """更新按钮悬停状态"""
        all_buttons = (self.menu_buttons + self.diff_buttons + self.game_buttons + 
                      self.end_buttons + self.lb_buttons + self.help_buttons)
        
        self.hovered_button = None
        
        for btn in all_buttons:
            if btn["rect"].collidepoint(pos):
                self.hovered_button = btn
                return True
        return False
