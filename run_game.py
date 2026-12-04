import sys
import os
import subprocess
from importlib.util import find_spec

# 导入环境检测模块
sys.path.insert(0, os.path.dirname(__file__))
from environment_checker import (
    Colors,
    init_console_colors,
    print_info,
    check_python_version,
    check_file_exists
)


# -------------------------- 配置项 --------------------------
REQUIRED_PYTHON_VERSION = (3, 10)
MAIN_FILE = "main.py"
GAME_NAME = "贪吃蛇"


def run_game():
    """启动游戏主程序"""
    print_info(f"\n{'='*50}")
    print_info(f"正在启动 {GAME_NAME}...")
    print_info(f"{'='*50}\n")
    try:
        from main import Game
        game = Game()
        game.run()
    except ImportError as e:
        print(f"{Colors.RED}[ERROR]{Colors.RESET} 导入主程序失败：{e}")
        print(f"{Colors.RED}[ERROR]{Colors.RESET} 请确保所有游戏文件完整且没有语法错误")
        input("\n按回车键退出...")
        sys.exit(1)
    except Exception as e:
        print(f"{Colors.RED}[ERROR]{Colors.RESET} 游戏运行出错：{e}")
        input("\n按回车键退出...")
        sys.exit(1)


# -------------------------- 主流程 --------------------------
if __name__ == "__main__":
    # 初始化控制台颜色
    init_console_colors()
    
    print(f"\n{Colors.BLUE}🚀 {GAME_NAME} 一键启动器 🚀{Colors.RESET}")
    print(f"{Colors.BLUE}{'-'*40}{Colors.RESET}\n")
    
    # 1. 检查Python版本
    check_python_version(REQUIRED_PYTHON_VERSION)
    
    # 相对路径从游戏目录解析，以便加载音频和图片。
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    check_file_exists(MAIN_FILE, "主程序文件")

    if find_spec("pygame") is None:
        print_info("正在安装 pygame-ce…")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "--only-binary=:all:", "pygame-ce"
        ])
        if result.returncode != 0:
            sys.exit(result.returncode)
    
    # 4. 启动游戏
    run_game()
