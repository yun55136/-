"""Air Combat — Main Entry Point"""

import os
import sys

# Disable SDL2 IME to prevent input method from intercepting WASD keys
os.environ["SDL_IME_SHOW_UI"] = "0"

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.game import Game
from src.core.resource_manager import ResourceManager
from src.scenes.menu_scene import MenuScene
from src.scenes.difficulty_scene import DifficultyScene
from src.scenes.skin_scene import SkinScene
from src.scenes.ranking_scene import RankingScene
from src.scenes.help_scene import HelpScene
from src.scenes.game_scene import GameScene
from src.scenes.pause_scene import PauseScene
from src.scenes.gameover_scene import GameOverScene


def main():
    # 创建游戏实例
    game = Game()

    # 预加载资源
    rm = ResourceManager()
    rm.preload_all()

    # 注册所有场景
    game.add_scene("menu", MenuScene(game))
    game.add_scene("difficulty", DifficultyScene(game))
    game.add_scene("skin", SkinScene(game))
    game.add_scene("ranking", RankingScene(game))
    game.add_scene("help", HelpScene(game))
    game.add_scene("game", GameScene(game))
    game.add_scene("pause", PauseScene(game))
    game.add_scene("gameover", GameOverScene(game))

    # 启动游戏
    game.run(start_scene="menu")


if __name__ == "__main__":
    main()
