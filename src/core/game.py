"""游戏主控制器 — 统一管理主循环和场景切换"""

import sys
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_SIZE, FPS, GAME_TITLE, BLACK,
    DIFFICULTY_EASY, DIFFICULTY_NORMAL, DIFFICULTY_HARD,
)


class Game:
    """游戏主类，管理场景和主循环"""

    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # 禁用文本输入，防止中文输入法拦截 WASD 按键
        pygame.key.stop_text_input()

        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.dt = 0.0  # 每帧时间增量(秒)

        # 场景管理
        self.scenes: dict[str, object] = {}
        self.current_scene: object | None = None
        self.current_scene_name: str = ""

        # 游戏全局状态（跨场景共享）
        self.difficulty: str = DIFFICULTY_EASY
        self.last_score: int = 0

        # 全局按键状态（事件驱动，替代 pygame.key.get_pressed()）
        self.keys_pressed: set[int] = set()

    def add_scene(self, name: str, scene):
        """注册场景"""
        self.scenes[name] = scene

    def switch_scene(self, name: str):
        """切换场景"""
        if name in self.scenes:
            # 切换到暂停时保存当前画面截图
            if name == "pause" and hasattr(self.scenes["pause"], "set_screenshot"):
                self.scenes["pause"].set_screenshot(self.screen.copy())

            if self.current_scene and hasattr(self.current_scene, "on_exit"):
                self.current_scene.on_exit()
            self.current_scene = self.scenes[name]
            self.current_scene_name = name
            if hasattr(self.current_scene, "on_enter"):
                self.current_scene.on_enter()

    def is_key_pressed(self, key: int) -> bool:
        """检查按键是否被按下（事件驱动）"""
        return key in self.keys_pressed

    def run(self, start_scene: str = "menu"):
        """启动游戏主循环"""
        self.switch_scene(start_scene)

        while self.running:
            self.dt = self.clock.tick(FPS) / 1000.0  # 转为秒

            # 处理事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    self.keys_pressed.add(event.key)

                    # ESC 在游戏场景中切换到暂停
                    if event.key == pygame.K_ESCAPE and self.current_scene_name == "game":
                        self.switch_scene("pause")

                elif event.type == pygame.KEYUP:
                    self.keys_pressed.discard(event.key)

                # 转发事件到当前场景
                if self.current_scene and hasattr(self.current_scene, "handle_event"):
                    self.current_scene.handle_event(event)

            # 更新
            if self.current_scene and hasattr(self.current_scene, "update"):
                self.current_scene.update(self.dt)

            # 绘制
            self.screen.fill(BLACK)
            if self.current_scene and hasattr(self.current_scene, "draw"):
                self.current_scene.draw(self.screen)

            pygame.display.flip()

        self.quit()

    def quit(self):
        """退出游戏"""
        pygame.quit()
        sys.exit()
