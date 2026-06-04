"""游戏场景 — 核心游戏玩法"""

import math
import pygame
from src.core.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, RED, GREEN, BLUE,
    PLAYER_MAX_HP, DIFFICULTY_EASY, DIFFICULTY_NORMAL, DIFFICULTY_HARD,
)
from src.core.resource_manager import ResourceManager
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.systems.spawn_system import SpawnSystem
from src.systems.collision_system import CollisionSystem
from src.systems.score_system import ScoreSystem
from src.systems.skin_system import SkinSystem
from src.systems.ranking_system import RankingSystem
from src.ui.hud import HUD


class GameScene:
    """游戏场景"""

    def __init__(self, game):
        self.game = game
        self.rm = ResourceManager()
        self.skin_system = SkinSystem()
        self.ranking_system = RankingSystem()

        # 系统
        self.score_system = ScoreSystem()
        self.spawn_system = SpawnSystem()
        self.collision_system = CollisionSystem()
        self.hud = HUD()

        # 背景图
        self.bg_image = self.rm.get_image("background")
        if self.bg_image:
            orig_w, orig_h = self.bg_image.get_size()
            scale = SCREEN_WIDTH / orig_w
            new_h = int(orig_h * scale)
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, new_h))
            self.bg_height = new_h
        self.bg_scroll = 0.0

        # 实体
        self.player: Player | None = None
        self.boss: Boss | None = None

        # Sprite组
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        # 状态
        self.game_over = False
        self.victory = False
        self.game_over_timer = 0.0
        self.score_saved = False

        # Boss入场
        self.boss_entering = False
        self.boss_entry_timer = 0.0

        # Boss击败暂停
        self.boss_killed_pause = False
        self.boss_killed_pause_timer = 0.0
        self.boss_killed_level_up = False

    def on_enter(self):
        """进入游戏场景"""
        if getattr(self, '_resume_mode', False):
            self._resume_mode = False
            return
        self._reset_game()

    def mark_resume(self):
        """标记为从暂停恢复"""
        self._resume_mode = True

    def _reset_game(self):
        """重置/初始化游戏"""
        skin = self.skin_system.get_current_skin()
        self.player = Player(skin)

        self.score_system.reset()
        self.spawn_system.reset()
        self.spawn_system.set_difficulty(self.game.difficulty)

        self.enemies.empty()
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.explosions.empty()

        self.boss = None
        self.game_over = False
        self.victory = False
        self.game_over_timer = 0.0
        self.score_saved = False
        self.boss_entering = False
        self.boss_entry_timer = 0.0
        self.boss_killed_pause = False
        self.boss_killed_pause_timer = 0.0
        self.boss_killed_level_up = False
        self.bg_scroll = 0.0

        self.rm.play_music("bgm.mp3", loops=-1, volume=0.4)

        diff_name = {"easy": "Easy", "normal": "Normal", "hard": "Hard"}.get(
            self.game.difficulty, "Easy"
        )
        self.hud.add_notification(f"Difficulty: {diff_name}", 2.0, WHITE)

    def on_exit(self):
        pass

    def handle_event(self, event):
        """处理输入事件"""
        if self.game_over or self.victory:
            return

        if not self.player or not self.player.is_alive:
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_j, pygame.K_k):
                if self.player.try_skill(event.key):
                    skill_name = "Fire Boost!" if event.key == pygame.K_j else "Energy Shield!"
                    self.hud.add_notification(skill_name, 1.5, BLUE)
                    self.rm.play_sound("shoot", 0.5)

    def update(self, dt):
        """每帧更新"""
        if self.game_over or self.victory:
            self.game_over_timer += dt
            if self.game_over_timer >= 3.0:
                self._end_game()
            self.hud.update(dt)
            self.explosions.update(dt)
            return

        # Boss击败后暂停2秒
        if self.boss_killed_pause:
            self.boss_killed_pause_timer -= dt
            self.explosions.update(dt)
            self.hud.update(dt)
            if self.boss_killed_pause_timer <= 0:
                self.boss_killed_pause = False
            return

        # 玩家移动和射击（纯事件驱动，不依赖 get_pressed）
        if self.player and self.player.is_alive:
            self.player.handle_input(self.game.keys_pressed, dt)
            self.player.update_timers(dt)

        # 刷怪
        self.spawn_system.set_score(self.score_system.get_score())
        spawn_result = self.spawn_system.update(dt)
        self._handle_spawn(spawn_result)

        # 敌人更新
        player_pos = (self.player.rect.centerx, self.player.rect.centery) if self.player else None
        for enemy in self.enemies:
            enemy.update(dt, player_pos)
            for b in enemy.bullets:
                self.enemy_bullets.add(b)
            enemy.bullets.empty()

        # Boss更新
        if self.boss and self.boss.hp > 0:
            self.boss.update(dt, player_pos, self.enemy_bullets)

        # Boss入场
        if self.boss_entering:
            self.boss_entry_timer -= dt
            if self.boss_entry_timer <= 0:
                self.boss_entering = False

        # Boss召唤小弟
        if self.boss and self.boss.hp > 0 and self.boss.state == "skill":
            skill = self.boss.current_skill
            boss_skill_id = getattr(self, '_last_boss_skill_id', None)
            current_skill_id = f"{id(self.boss)}_{skill}"
            if boss_skill_id != current_skill_id:
                self._last_boss_skill_id = current_skill_id
                if skill == "summon_scouts":
                    self.spawn_system.add_summons("scout", 3, self.boss.rect)
                elif skill == "summon_shooters":
                    self.spawn_system.add_summons("shooter", 3, self.boss.rect)
                elif skill == "summon_tanks":
                    self.spawn_system.add_summons("tank", 3, self.boss.rect)

        # 设置追踪导弹目标
        if self.player and self.player.is_alive:
            for b in self.enemy_bullets:
                if b.homing and b.target is None:
                    b.target = self.player

        # 子弹更新
        self.player_bullets.update(dt)
        self.enemy_bullets.update(dt)

        # 追踪导弹爆炸处理
        self._handle_bullet_explosions()

        # 收集玩家子弹
        if self.player and self.player.is_alive:
            for b in self.player.bullets:
                self.player_bullets.add(b)
            self.player.bullets.empty()

        # 爆炸更新
        self.explosions.update(dt)

        # 碰撞检测
        events = self.collision_system.update(
            self.player, self.enemies, self.boss,
            self.player_bullets, self.enemy_bullets,
            self.explosions, self.score_system
        )

        for evt in events:
            if evt["type"] == "boss_killed":
                self._on_boss_killed()
            elif evt["type"] == "player_killed":
                self._on_player_death()

        # HUD更新
        self.hud.update(dt)

        # 胜利条件
        if self.spawn_system.all_bosses_defeated and not self.boss and not self.victory:
            self.victory = True
            self.game_over_timer = 0.0
            self.boss_killed_pause = False
            self.rm.stop_music()
            self.hud.add_notification("Victory!", 3.0, GREEN)
            self.rm.play_sound("boss", 0.8)

        # 滚动背景
        if self.bg_image:
            self.bg_scroll += 1.0 * dt * 60
            if self.bg_scroll >= self.bg_height:
                self.bg_scroll -= self.bg_height

    def _handle_bullet_explosions(self):
        """处理追踪导弹爆炸：范围伤害 + 特效"""
        if not self.player or not self.player.is_alive:
            return

        px, py = self.player.rect.centerx, self.player.rect.centery
        for bullet in list(self.enemy_bullets):
            if not getattr(bullet, 'exploded', False):
                continue
            # 爆炸特效
            self._spawn_explosion(bullet.rect.centerx, bullet.rect.centery)
            # 范围伤害判定
            dist = ((bullet.rect.centerx - px) ** 2 + (bullet.rect.centery - py) ** 2) ** 0.5
            if dist <= bullet.explode_radius + self.player.rect.width // 2:
                self.player.take_damage(bullet.damage)
            bullet.kill()

    def _spawn_explosion(self, cx: float, cy: float):
        """生成爆炸特效"""
        from src.entities.explosion import Explosion
        exp = Explosion(cx, cy, scale=1.5)
        self.explosions.add(exp)
        self.rm.play_sound("explosion", 0.5)

    def _handle_spawn(self, result):
        """处理刷怪结果"""
        if result is None:
            return

        if result["type"] == "enemy":
            enemy = Enemy(result["x"], result["y"], result["enemy_type"])
            self.enemies.add(enemy)

        elif result["type"] == "boss":
            self.boss = Boss(boss_type=result["boss_type"])
            self.boss_entering = True
            self.boss_entry_timer = 1.5
            self.hud.add_notification("⚠ WARNING! Boss Approaching!", 3.0, RED)
            self.rm.play_music("boss.ogg", loops=-1, volume=0.6, force=True)

        elif result["type"] == "summon":
            enemy = Enemy(result["x"], result["y"], result["enemy_type"])
            self.enemies.add(enemy)

    def _on_boss_killed(self):
        """Boss被击败"""
        if not self.boss:
            return
        level_up = False
        if self.player:
            old_level = self.player.level
            self.player.on_boss_kill()
            if self.player.level > old_level:
                level_up = True

        self.spawn_system.on_boss_defeated()
        self.boss = None
        self.rm.play_sound("explosion", 0.7)

        # 最后一个Boss直接停音乐，否则切回BGM
        if self.spawn_system.all_bosses_defeated:
            self.rm.stop_music()
        else:
            self.rm.play_music("bgm.mp3", loops=-1, volume=0.4, force=True)

        # 触发2秒暂停，展示击败和升级信息
        self.boss_killed_pause = True
        self.boss_killed_pause_timer = 2.0
        self.boss_killed_level_up = level_up

    def _on_player_death(self):
        """玩家死亡"""
        self.game_over = True
        self.game_over_timer = 0.0
        self.boss_killed_pause = False
        self.hud.add_notification("Game Over", 3.0, RED)
        self.rm.play_sound("explosion", 0.8)
        self.rm.stop_music()

    def _end_game(self):
        """结束游戏，跳转到结算"""
        if not self.score_saved:
            score = self.score_system.get_score()
            self.ranking_system.add_score(score)
            self.game.last_score = score
            self.score_saved = True

        self.game.switch_scene("gameover")

    def draw(self, screen):
        """绘制游戏画面"""
        self._draw_background(screen)

        # Boss激光预警
        if self.boss and self.boss.hp > 0 and self.boss.laser_warning_active:
            self._draw_laser_warning(screen)

        # Boss激光
        if self.boss and self.boss.hp > 0 and self.boss.laser_active:
            self._draw_laser(screen)

        # 敌人
        self.enemies.draw(screen)

        # Boss
        if self.boss and self.boss.hp > 0:
            screen.blit(self.boss.image, self.boss.rect)

        # 子弹
        self.player_bullets.draw(screen)
        self.enemy_bullets.draw(screen)

        # 爆炸
        self.explosions.draw(screen)

        # 玩家
        if self.player and self.player.is_alive:
            self.player.draw(screen)

        # Boss击败暂停提示
        if self.boss_killed_pause:
            self._draw_boss_killed_overlay(screen)

        # HUD
        score = self.score_system.get_score()
        diff_name = {"easy": "Easy", "normal": "Normal", "hard": "Hard"}.get(
            self.game.difficulty, "Easy"
        )
        self.hud.draw(screen, self.player, score, diff_name, self.boss)

        # 游戏结束/胜利遮罩
        if self.game_over or self.victory:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(120)
            screen.blit(overlay, (0, 0))

            if self.victory:
                text = self.rm.make_text("Victory!", 36, GREEN)
            else:
                text = self.rm.make_text("Game Over", 36, RED)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2,
                                SCREEN_HEIGHT // 2 - 40))

    def _draw_boss_killed_overlay(self, screen):
        """Boss击败后的暂停提示"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(100)
        screen.blit(overlay, (0, 0))

        text1 = self.rm.make_text("Boss Defeated!", 36, GREEN)
        screen.blit(text1, (SCREEN_WIDTH // 2 - text1.get_width() // 2,
                            SCREEN_HEIGHT // 2 - 50))

        if self.boss_killed_level_up:
            text2 = self.rm.make_text("Level Up!", 30, BLUE)
            screen.blit(text2, (SCREEN_WIDTH // 2 - text2.get_width() // 2,
                                SCREEN_HEIGHT // 2 + 10))

    def _draw_background(self, screen):
        """绘制滚动背景图"""
        if self.bg_image:
            y1 = -self.bg_scroll
            screen.blit(self.bg_image, (0, int(y1)))
            y2 = y1 + self.bg_height
            if y2 < SCREEN_HEIGHT:
                screen.blit(self.bg_image, (0, int(y2)))
        else:
            screen.fill((5, 5, 20))

    def _draw_laser_warning(self, screen):
        """绘制激光预警线（自定义绘制）"""
        warn_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        t = pygame.time.get_ticks() * 0.001
        flash = abs(math.sin(t * 6.0))  # 快速闪烁 0~1
        alpha = int(80 + flash * 140)

        cx = int(self.boss.rect.centerx)
        cy = int(self.boss.rect.centery)

        # 外层扩散光晕
        glow_width = int(4 + flash * 10)
        glow_alpha = int(alpha * 0.4)
        pygame.draw.line(warn_surf, (255, 40, 40, glow_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), glow_width)
        pygame.draw.line(warn_surf, (255, 40, 40, glow_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), glow_width)

        # 主体预警线
        line_alpha = alpha
        pygame.draw.line(warn_surf, (255, 60, 60, line_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), 3)
        pygame.draw.line(warn_surf, (255, 60, 60, line_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), 3)

        # 核心亮线
        core_alpha = int(alpha * 1.2) if alpha * 1.2 <= 255 else 255
        pygame.draw.line(warn_surf, (255, 180, 180, core_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), 1)
        pygame.draw.line(warn_surf, (255, 180, 180, core_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), 1)

        screen.blit(warn_surf, (0, 0))

    def _draw_laser(self, screen):
        """绘制十字激光（自定义绘制，多层光晕 + 核心光束 + 能量粒子）"""
        laser_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        t = pygame.time.get_ticks() * 0.001

        cx = int(self.boss.rect.centerx)
        cy = int(self.boss.rect.centery)

        # 脉冲系数
        pulse = 0.75 + 0.25 * math.sin(t * 8.0)

        # --- 第1层：最外层扩散光晕（宽、低透明度） ---
        outer_width = 28
        outer_alpha = int(30 * pulse)
        pygame.draw.line(laser_surf, (255, 20, 20, outer_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), outer_width)
        pygame.draw.line(laser_surf, (255, 20, 20, outer_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), outer_width)

        # --- 第2层：中层光晕 ---
        mid_width = 16
        mid_alpha = int(70 * pulse)
        pygame.draw.line(laser_surf, (255, 30, 30, mid_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), mid_width)
        pygame.draw.line(laser_surf, (255, 30, 30, mid_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), mid_width)

        # --- 第3层：内层光晕 ---
        inner_width = 8
        inner_alpha = int(140 * pulse)
        pygame.draw.line(laser_surf, (255, 50, 50, inner_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), inner_width)
        pygame.draw.line(laser_surf, (255, 50, 50, inner_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), inner_width)

        # --- 第4层：核心光束（橙红渐变） ---
        beam_width = 4
        beam_alpha = int(220 * pulse)
        pygame.draw.line(laser_surf, (255, 100, 50, beam_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), beam_width)
        pygame.draw.line(laser_surf, (255, 100, 50, beam_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), beam_width)

        # --- 第5层：最亮核心（白热） ---
        core_width = 2
        core_alpha = int(255 * pulse)
        pygame.draw.line(laser_surf, (255, 255, 220, core_alpha),
                         (0, cy), (SCREEN_WIDTH, cy), core_width)
        pygame.draw.line(laser_surf, (255, 255, 220, core_alpha),
                         (cx, 0), (cx, SCREEN_HEIGHT), core_width)

        # --- 十字交叉点的高亮光斑 ---
        spot_radius = int(12 + 4 * math.sin(t * 10.0))
        for r in range(spot_radius, 0, -1):
            spot_alpha = int(80 * (r / spot_radius) * pulse)
            pygame.draw.circle(laser_surf, (255, 255, 200, spot_alpha),
                               (cx, cy), r)

        # --- 沿光束的能量粒子 ---
        for offset in range(40, SCREEN_WIDTH, 60):
            px = offset
            py = cy
            flicker = 0.5 + 0.5 * math.sin(t * 15.0 + offset * 0.1)
            particle_alpha = int(180 * pulse * flicker)
            particle_r = 3
            for pr in range(particle_r, 0, -1):
                pa = int(particle_alpha * (pr / particle_r))
                pygame.draw.circle(laser_surf, (255, 200, 100, pa),
                                   (px, py), pr)
        for offset in range(40, SCREEN_HEIGHT, 60):
            px = cx
            py = offset
            flicker = 0.5 + 0.5 * math.sin(t * 15.0 + offset * 0.1)
            particle_alpha = int(180 * pulse * flicker)
            particle_r = 3
            for pr in range(particle_r, 0, -1):
                pa = int(particle_alpha * (pr / particle_r))
                pygame.draw.circle(laser_surf, (255, 200, 100, pa),
                                   (px, py), pr)

        screen.blit(laser_surf, (0, 0))
