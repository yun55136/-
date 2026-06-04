"""资源管理器 — 负责加载和缓存所有游戏资源"""

import os
import pygame
from src.core.settings import (
    ASSETS_IMAGES, ASSETS_SOUNDS, ASSETS_FONTS,
    FONT_SIZE_SMALL, FONT_SIZE_NORMAL, FONT_SIZE_LARGE, FONT_SIZE_HUGE,
    WHITE,
)


class ResourceManager:
    """单例资源管理器"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.images: dict[str, pygame.Surface] = {}
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.fonts: dict[int, pygame.font.Font] = {}

    # ====== 图片 ======

    def load_image(self, key: str, path: str, scale: float = 1.0,
                   use_alpha: bool = True, colorkey: tuple | None = None) -> pygame.Surface:
        """加载图片并缓存"""
        if key in self.images:
            return self.images[key]

        full_path = os.path.join(ASSETS_IMAGES, path)
        if not os.path.exists(full_path):
            return self._create_placeholder(key, (32, 32))

        img = pygame.image.load(full_path)
        if use_alpha:
            img = img.convert_alpha()
        else:
            img = img.convert()
            if colorkey:
                img.set_colorkey(colorkey)

        if scale != 1.0:
            w, h = img.get_size()
            img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))

        self.images[key] = img
        return img

    def get_image(self, key: str) -> pygame.Surface | None:
        """获取已缓存的图片"""
        return self.images.get(key)

    # ====== 音效 ======

    def load_sound(self, key: str, path: str) -> pygame.mixer.Sound | None:
        """加载音效并缓存"""
        if key in self.sounds:
            return self.sounds[key]

        full_path = os.path.join(ASSETS_SOUNDS, path)
        if not os.path.exists(full_path):
            return None

        try:
            sound = pygame.mixer.Sound(full_path)
            self.sounds[key] = sound
            return sound
        except (pygame.error, Exception):
            return None

    def get_sound(self, key: str) -> pygame.mixer.Sound | None:
        return self.sounds.get(key)

    def play_sound(self, key: str, volume: float = 1.0):
        """播放音效"""
        sound = self.get_sound(key)
        if sound:
            try:
                sound.set_volume(volume)
                sound.play()
            except pygame.error:
                pass

    # ====== 音乐 ======

    def play_music(self, path: str, loops: int = -1, volume: float = 0.5,
                   force: bool = False):
        """播放背景音乐（已在播放则保持，force=True 强制切换）"""
        if pygame.mixer.music.get_busy() and not force:
            return
        full_path = os.path.join(ASSETS_SOUNDS, path)
        if os.path.exists(full_path):
            try:
                pygame.mixer.music.load(full_path)
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(loops)
            except pygame.error:
                pass  # 音频格式不兼容时静默跳过

    @staticmethod
    def stop_music():
        pygame.mixer.music.stop()

    # ====== 字体 ======

    def get_font(self, size: int) -> pygame.font.Font:
        """获取字体，使用英文 mouldy-cheese 字体"""
        if size not in self.fonts:
            # 加载 MouldyCheese 英文字体
            font_path = os.path.join(ASSETS_FONTS, "mouldy-cheese-font", "MouldyCheeseRegular-WyMWG.ttf")
            if os.path.exists(font_path):
                try:
                    self.fonts[size] = pygame.font.Font(font_path, size)
                except Exception:
                    self.fonts[size] = pygame.font.Font(None, size)
            else:
                self.fonts[size] = pygame.font.Font(None, size)
        return self.fonts[size]

    def make_text(self, text: str, size: int = FONT_SIZE_NORMAL,
                  color: tuple = WHITE, antialias: bool = True) -> pygame.Surface:
        """创建文本Surface"""
        font = self.get_font(size)
        return font.render(str(text), antialias, color)

    # ====== 预加载 ======

    def preload_all(self):
        """预加载所有游戏资源"""
        # 玩家
        self.load_image("player_default", "player/player.png")
        self.load_image("player_blue", "skins/blue.png")
        self.load_image("player_red", "skins/red.png")
        self.load_image("player_purple", "skins/purple.png")

        # 子弹
        self.load_image("bullet_player", "bullets/player_bullet.png")
        self.load_image("bullet_enemy", "bullets/enemy_bullet.png")

        # 敌人
        self.load_image("enemy_scout", "enemies/scout.png")
        self.load_image("enemy_shooter", "enemies/shooter.png")
        self.load_image("enemy_tank", "enemies/tank.png")

        # Boss
        self.load_image("boss_small", "bosses/boss_small.png")
        self.load_image("boss_medium", "bosses/boss_medium.png")
        self.load_image("boss_large", "bosses/boss_large.png")

        # 特效
        self.load_image("explosion", "effects/explosion.png")
        self.load_image("laser", "effects/laser.png")

        # 背景
        self.load_image("background", "backgrounds/back.png")

        # 音效
        self.load_sound("shoot", "shoot.mp3")
        self.load_sound("explosion", "explosion.wav")
        self.load_sound("boss", "boss.ogg")

    def _create_placeholder(self, key: str, size: tuple[int, int]) -> pygame.Surface:
        """创建占位图（资源缺失时使用）"""
        surf = pygame.Surface(size, pygame.SRCALPHA)
        colors = {
            "player": (0, 100, 255),
            "bullet_player": (0, 255, 255),
            "bullet_enemy": (255, 100, 0),
            "enemy": (255, 80, 80),
            "boss": (255, 0, 0),
            "explosion": (255, 200, 0),
            "laser": (255, 0, 255),
        }
        color = (200, 200, 200)
        for k, c in colors.items():
            if k in key:
                color = c
                break
        surf.fill(color)
        return surf
