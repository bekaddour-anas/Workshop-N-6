"""
Game Model integrating six design patterns:
Creational: Factory Method, Abstract Factory, Builder.
Behavioural: Strategy, Observer, Decorator.
"""
import random
import pygame
from settings import WIDTH, HEIGHT, PLAYER_START, INITIAL_HEALTH, LIGHTNING_RANGE, FPS
from models.player_model import PlayerModel
from models.player_abilities import InvincibilityDecorator
from models.shooting_events import AmmoSystem, InfoPanelObserver, ShootingEvent, ShootingEventManager
from models.monster_factory import MonsterFactoryRegistry
from models.world_factory import FantasyWorldFactory, SpaceWorldFactory
from models.level_builder import LevelBuilder, LevelDirector, GameLevel


class GameModel:
    def __init__(self) -> None:
        self.screen_rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.fantasy_factory = FantasyWorldFactory()
        self.space_factory = SpaceWorldFactory()
        self.builder = LevelBuilder()
        self.director = LevelDirector(self.builder)
        self.current_level_num = 1

        # Observer pattern: the shooting event manager is the Subject.
        self.ammo_system = AmmoSystem(magazine_capacity=60)
        self.info_panel_observer = InfoPanelObserver(self.ammo_system)
        self.shooting_events = ShootingEventManager()
        self.shooting_events.subscribe(self.ammo_system)
        self.shooting_events.subscribe(self.info_panel_observer)

        self.reset(level_num=1)

    def _create_level(self, level_num: int) -> GameLevel:
        if level_num == 1:
            return self.director.build_fantasy_level(self.fantasy_factory)
        return self.director.build_space_level(self.space_factory)

    def reset(self, level_num: int | None = None) -> None:
        if level_num is not None:
            self.current_level_num = level_num

        self.ammo_system.reload()
        self.player = PlayerModel(*PLAYER_START, ammo_system=self.ammo_system)
        self.active_level = self._create_level(self.current_level_num)

        # Equip the world-compatible weapon built for this level.
        self.player.equip_weapon(self.active_level.weapon)

        self.monsters = self.active_level.monsters
        self.rewards = self.active_level.rewards
        self.score = 0
        self.health = INITIAL_HEALTH
        self.game_over = False
        self.hit_flash_timer = 0
        self.events: list[str] = []
        self.status_message = f"{self.active_level.title} ({self.active_level.background.name})"
        self.info_panel_observer.show_message("Single Shot selected | SPACE to fire", frames=180)

    def switch_world_level(self) -> None:
        """Switches between Level 1 (Fantasy World) and Level 2 (Space World)."""
        next_lvl = 2 if self.current_level_num == 1 else 1
        self.reset(level_num=next_lvl)

    def set_shooting_strategy(self, strategy_name: str) -> None:
        if self.game_over:
            return
        self.player.set_shooting_strategy(strategy_name)
        label = self.player.shooting_strategy.name
        self.status_message = f"FIRE MODE: {label}"
        self.info_panel_observer.show_message(f"Shooting mode changed: {label}", frames=180)

    def shoot(self) -> None:
        """Ask the current Strategy to fire and publish an event if it succeeds."""
        if self.game_over:
            return
        bullets = self.player.shoot()
        self._publish_shots(bullets)
        if not bullets and self.ammo_system.ammo <= 0:
            self.info_panel_observer.show_message("Out of ammo! Press X to reload.", frames=180)

    def stop_shooting(self) -> None:
        self.player.release_shooting_key()

    def reload_ammo(self) -> None:
        if self.game_over:
            return
        self.ammo_system.reload()
        self.info_panel_observer.show_message(
            f"Magazine reloaded: {self.ammo_system.ammo}/{self.ammo_system.magazine_capacity}",
            frames=150,
        )

    def _publish_shots(self, bullets: list[dict]) -> None:
        if not bullets:
            return
        self.player.bullets.extend(bullets)
        self.shooting_events.notify(
            ShootingEvent(
                bullets_fired=len(bullets),
                strategy_name=self.player.shooting_strategy.name,
            )
        )

    def spawn_monster_on_demand(self, monster_type: str) -> None:
        """Factory Method: spawns Zombie, Dragon, or Robot into the active session."""
        if self.game_over or len(self.monsters) >= 6:
            return
        spawn_pos = (
            random.randint(WIDTH // 2 + 20, WIDTH - 270),
            random.randint(45, HEIGHT - 220),
        )
        new_monster = MonsterFactoryRegistry.create(monster_type, spawn_pos=spawn_pos)
        self.monsters.append(new_monster)
        self.status_message = f"Spawned {new_monster.profile.name} (Factory Method)"

    @property
    def monster(self):
        return self.monsters[0] if self.monsters else None

    def update(self, move_dx: int, move_dy: int) -> None:
        self.events = []
        self.info_panel_observer.update()
        if self.game_over:
            return
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        self.player.move(move_dx, move_dy, self.screen_rect)
        automatic_shots = self.player.update(self.screen_rect)
        self._publish_shots(automatic_shots)

        for monster in self.monsters:
            monster.update(self.player)

        # Reward pickup: every reward grants one minute of invincibility.
        for reward in self.rewards:
            if not reward.collected and self.player.rect.colliderect(reward.rect):
                reward.collected = True
                self.score += reward.points
                self.health = min(INITIAL_HEALTH + 3, self.health + reward.heal_amount)
                self.player.activate_invincibility(60 * FPS)
                self.status_message = (
                    f"Collected {reward.name} (+{reward.points} pts, +{reward.heal_amount} HP) "
                    "— Invincible for 60 seconds!"
                )
                self.info_panel_observer.show_message("INVINCIBILITY activated for 60 seconds!", frames=240)

        # Projectile collisions.
        for bullet in self.player.bullets[:]:
            target = next((m for m in self.monsters if bullet["rect"].colliderect(m.rect)), None)
            if target is not None:
                self.player.bullets.remove(bullet)
                defeated = target.take_damage(bullet["damage"])
                self.score += 5 if defeated else 1
                self.events.append("monster_hit")

        # Lightning ability affects every monster in range.
        if self.player.lightning_timer == 27:
            targets = [
                m for m in self.monsters
                if pygame.Vector2(self.player.rect.center).distance_to(m.rect.center) <= LIGHTNING_RANGE
            ]
            if targets:
                self.score += 10 * len(targets)
                self.events.append("lightning_finish")
                for monster in targets:
                    monster.respawn()

        # Monster whip or body contact damages player.
        for monster in self.monsters:
            if monster.is_whipping and not monster.whip_hit_registered:
                if any(box.colliderect(self.player.rect) for box in monster.get_whip_hit_rects()):
                    monster.whip_hit_registered = True
                    self.apply_damage_to_player(1)
                    break

            player_core = self.player.rect.inflate(-35, -30)
            monster_core = monster.rect.inflate(-90, -40)
            if player_core.colliderect(monster_core):
                self.apply_damage_to_player(1)
                monster.respawn()
                break

    def apply_damage_to_player(self, amount: int) -> None:
        # Decorator pattern: InvincibilityDecorator intercepts damage temporarily.
        if self.player.is_invincible:
            self.info_panel_observer.show_message(
                f"Damage blocked! Invincible for {self.player.invincibility_seconds_remaining}s",
                frames=90,
            )
            return
        self.health = max(0, self.health - amount)
        self.hit_flash_timer = 12
        self.events.append("player_hit")
        if self.health <= 0:
            self.game_over = True
