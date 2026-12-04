import pygame
import os
from settings import *


class AssetManager:
    """资源管理器：管理字体和音效"""
    
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.sounds = {}
        self.sf = None
        self.tf = None
        self.mf = None
        self.lf = None
        self.hf = None
        self.chinese_font = None
        self.music_playing = False
        self.muted = False
        self.menu_background = None
        
        self.feedback_text = ""
        self.feedback_timer = 0
        self.feedback_duration = 2000
    
    def load_fonts(self):
        """加载字体"""
        """优先使用游戏中文字体"""
        font = None
        try:
            chinese_font_path = os.path.join(self.base_dir, "fonts", "NotoSansSC[wght].ttf")
            if os.path.exists(chinese_font_path):
                font = pygame.font.Font(chinese_font_path, 18)
                print(f"[SUCCESS] 加载游戏中文字体成功")
        except Exception as e:
            print(f"[WARNING] 加载游戏中文字体失败: {e}")
        
        if font is None:
            # 尝试系统字体
            font_names = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "Arial"]
            for font_name in font_names:
                try:
                    font = pygame.font.SysFont(font_name, 18)
                    print(f"[SUCCESS] 加载系统字体成功: {font_name}")
                    break
                except:
                    continue
        
        if font is None:
            font = pygame.font.Font(None, 18)
            print(f"[WARNING] 使用默认字体")
        
        """根据字体类型创建不同大小的字体"""
        try:
            chinese_font_path = os.path.join(self.base_dir, "fonts", "NotoSansSC[wght].ttf")
            if os.path.exists(chinese_font_path):
                self.sf = pygame.font.Font(chinese_font_path, 18)
                self.tf = pygame.font.Font(chinese_font_path, 20)
                self.mf = pygame.font.Font(chinese_font_path, 24)
                self.lf = pygame.font.Font(chinese_font_path, 48)
                self.hf = pygame.font.Font(chinese_font_path, 36)
                self.chinese_font = pygame.font.Font(chinese_font_path, 24)
            else:
                """使用默认系统字体"""
                self.sf = pygame.font.SysFont("Microsoft YaHei", 18)
                self.tf = pygame.font.SysFont("Microsoft YaHei", 20)
                self.mf = pygame.font.SysFont("Microsoft YaHei", 24)
                self.lf = pygame.font.SysFont("Microsoft YaHei", 48)
                self.hf = pygame.font.SysFont("Microsoft YaHei", 36)
                self.chinese_font = pygame.font.SysFont("Microsoft YaHei", 24)
            print("[SUCCESS] 所有字体加载成功")
        except Exception as e:
            print(f"[ERROR] 字体加载失败: {e}")
            """回退到默认字体"""
            self.sf = pygame.font.Font(None, 18)
            self.tf = pygame.font.Font(None, 20)
            self.mf = pygame.font.Font(None, 24)
            self.lf = pygame.font.Font(None, 48)
            self.hf = pygame.font.Font(None, 36)
            self.chinese_font = pygame.font.Font(None, 24)
    
    def load_images(self):
        """加载界面图片"""
        if os.path.exists(MENU_BACKGROUND):
            try:
                self.menu_background = pygame.image.load(MENU_BACKGROUND)
                self.menu_background = pygame.transform.scale(
                    self.menu_background, 
                    (WIDTH, HEIGHT)
                )
                print("[SUCCESS] 加载菜单背景图片成功")
            except Exception as e:
                print(f"[WARNING] 加载菜单背景图片失败：{e}")
                self.menu_background = None
    
    def load_sounds(self):
        """加载音效和背景音乐"""
        """音效映射"""
        sound_mapping = {
            "eat": SOUND_EAT,
            "pu": SOUND_POWER_UP,
            "go": SOUND_GAME_OVER,
            "win": SOUND_WIN,
            "clk": SOUND_CLICK
        }
        
        """加载音效（空路径直接跳过）"""
        for sound_key, sound_path in sound_mapping.items():
            if not sound_path or not os.path.exists(sound_path):
                continue
            try:
                self.sounds[sound_key] = pygame.mixer.Sound(sound_path)
                self.sounds[sound_key].set_volume(0.7)
            except Exception as e:
                print(f"[WARNING] 加载音效失败 {sound_path}: {e}")
        
        """加载背景音乐"""
        if MUSIC_BG and os.path.exists(MUSIC_BG):
            try:
                pygame.mixer.music.load(MUSIC_BG)
                pygame.mixer.music.set_volume(0.2)
                pygame.mixer.music.play(-1, fade_ms=2000)
                self.music_playing = True
            except Exception as e:
                print(f"[WARNING] 加载背景音乐失败: {e}")
                self.music_playing = False
    
    def play_sound(self, sound_key):
        """播放音效（静音/无音效时跳过"""
        if not self.muted and sound_key in self.sounds and self.sounds[sound_key]:
            try:
                self.sounds[sound_key].play()
            except:
                pass
    
    def toggle_mute(self):
        """切换静音状态，返回反馈文本"""
        self.muted = not self.muted
        if self.muted:
            pygame.mixer.music.pause()
            return "已静音"
        else:
            if self.music_playing:
                pygame.mixer.music.unpause()
            return "音效已开启"
    
    def start_menu_music(self):
        """开始播放菜单背景音乐"""
        if not self.muted and self.music_playing:
            try:
                pygame.mixer.music.unpause()
            except:
                pass
    
    def stop_menu_music(self):
        """停止播放菜单背景音乐"""
        try:
            pygame.mixer.music.pause()
        except:
            pass
    
    def update_feedback(self):
        """更新反馈提示"""
        if self.feedback_text and self.feedback_timer > 0:
            current_time = pygame.time.get_ticks()
            if current_time - self.feedback_timer > self.feedback_duration:
                self.feedback_text = ""
                self.feedback_timer = 0
    
    def set_feedback(self, text):
        """设置反馈提示"""
        self.feedback_text = text
        self.feedback_timer = pygame.time.get_ticks()
