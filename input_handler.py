import pygame
import sys
import os
import ctypes


def setup_input_system():
    """设置输入系统，禁用输入法干扰"""
    os.environ["SDL_IME_SHOW_UI"] = "0"
    
    if sys.platform == "win32":
        try:
            if sys.version_info >= (3, 9):
                imm32 = ctypes.WinDLL("imm32", use_last_error=True)
            else:
                imm32 = ctypes.WinDLL("imm32")
            imm32.ImmDisableIME(0)
            print(f"[INFO] Windows输入法已禁用 (Python {sys.version_info.major}.{sys.version_info.minor})")
        except Exception as e:
            print(f"[WARNING] Windows输入法禁用失败：{e}")
            print("[INFO] 游戏仍可正常运行，建议手动切换到英文输入法")
    
    pygame.key.stop_text_input()
    pygame.key.set_text_input_rect((0, 0, 0, 0))
