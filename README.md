# Python 贪吃蛇

一个用 Python 和 Pygame 编写的桌面贪吃蛇游戏，包含经典关卡、无尽模式、道具、连击和本地排行榜。

## 安装与启动

推荐使用 Python 3.10 或更新版本。克隆仓库或下载 ZIP 并解压后，在仓库根目录打开终端，运行以下命令。

```shell
python -m pip install --only-binary=:all: pygame-ce
python main.py
```

`pygame-ce` 安装后仍用 `import pygame`，已在 Windows 64 位和 Python 3.14 上验证。若系统的 Python 命令是 `python3`，将上述命令里的 `python` 换成 `python3`。

也可以运行 `python run_game.py`，由启动器检查 `pygame` 模块，缺失时自动安装 `pygame-ce`。

## 操作

| 按键 | 功能 |
| --- | --- |
| 方向键 | 控制移动 |
| `P` 或 `Esc` | 暂停或继续游戏 |
| `M` | 切换静音 |
| `R` | 在结算界面重新开始 |

主菜单支持鼠标点击和数字键操作。

## 项目结构

- 根目录的 Python 文件包含游戏入口、界面、游戏逻辑和启动器。
- `fonts/` 存放中文字体，`photo/` 存放菜单背景图。
- `sound/` 存放游戏音效，`music/` 存放原版背景音乐。
