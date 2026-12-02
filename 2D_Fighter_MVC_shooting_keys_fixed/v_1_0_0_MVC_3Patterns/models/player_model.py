"""Player state, projectiles, interchangeable shooting strategy and abilities."""
import math
import pygame
from settings import PLAYER_SPEED, PLAYER_SIZE, BULLET_SPEED, LIGHTNING_COOLDOWN
from models.player_abilities import (
    BasicPlayerAbility,
    InvincibilityDecorator,
    SpeedBoostDecorator,
    AttackPowerDecorator,
)
from models.shooting_strategies import create_shooting_strategy


class PlayerModel:
    def __init__(self, x: int, y: int, ammo_system=None) -> None:
        self.rect = pygame.Rect(x, y, *PLAYER_SIZE)
        self.base_speed = PLAYER_SPEED
        self.facing_right = True
        self.bullets: list[dict] = []
        if ammo_system is None:
            # Keep the old two-argument constructor usable for standalone tests/tools.
            from models.shooting_events import AmmoSystem
            ammo_system = AmmoSystem(magazine_capacity=60)
        self.ammo_system = ammo_system

        self.shot_cooldown = 0
        self.lightning_cooldown = 0
        self.lightning_timer = 0
        self.burst_remaining = 0
        self.burst_timer = 0
        self.trigger_held = False
        self.shooting_strategy = create_shooting_strategy("single")

        # Decorator pattern: abilities can be wrapped around this base profile.
        self.ability = BasicPlayerAbility()

        # World-compatible weapon attributes (supplied by Abstract Factory via LevelBuilder).
        self.weapon_name = "Standard Blaster"
        self.weapon_color = (255, 225, 100)
        self.weapon_damage = 1
        self.bullet_speed = BULLET_SPEED

    @property
    def is_invincible(self) -> bool:
        return self.ability.is_invincible

    @property
    def invincibility_seconds_remaining(self) -> int:
        return self.ability.invincibility_seconds_remaining

    @property
    def speed_boost_seconds_remaining(self) -> int:
        return self.ability.speed_boost_seconds_remaining

    @property
    def attack_boost_seconds_remaining(self) -> int:
        return self.ability.attack_boost_seconds_remaining

    @property
    def ammo(self) -> int:
        return self.ammo_system.ammo

    def equip_weapon(self, weapon) -> None:
        """Equips a WorldWeapon instance onto the player."""
        self.weapon_name = weapon.name
        self.weapon_color = weapon.color
        self.weapon_damage = weapon.damage
        self.bullet_speed = weapon.speed

    def set_shooting_strategy(self, strategy_name: str) -> None:
        self.shooting_strategy = create_shooting_strategy(strategy_name)
        self.trigger_held = False
        self.burst_remaining = 0
        self.burst_timer = 0
        self.shot_cooldown = 0

    def release_shooting_key(self) -> None:
        self.trigger_held = False

    def cast_lightning(self) -> bool:
        if self.lightning_cooldown > 0:
            return False
        self.lightning_cooldown = LIGHTNING_COOLDOWN
        self.lightning_timer = 28
        return True

    def activate_invincibility(self, duration_frames: int) -> None:
        """Apply or refresh the invincibility decorator without losing other abilities."""
        if not self.ability.refresh_invincibility(duration_frames):
            self.ability = InvincibilityDecorator(self.ability, duration_frames)

    def activate_speed_boost(self, duration_frames: int, multiplier: float = 1.5) -> None:
        self.ability = SpeedBoostDecorator(self.ability, duration_frames, multiplier)

    def activate_attack_boost(self, duration_frames: int, multiplier: float = 2.0) -> None:
        self.ability = AttackPowerDecorator(self.ability, duration_frames, multiplier)

    def move(self, dx: int, dy: int, screen_rect: pygame.Rect) -> None:
        if dx > 0:
            self.facing_right = True
        elif dx < 0:
            self.facing_right = False
        effective_speed = max(1, round(self.base_speed * self.ability.speed_multiplier))
        self.rect.x += dx * effective_speed
        self.rect.y += dy * effective_speed
        self.rect.clamp_ip(screen_rect)

    def create_projectile(self, direction_x: float, direction_y: float, radial: bool = False) -> dict:
        """Create one projectile in the requested direction."""
        projectile = pygame.Rect(0, 0, 18 if radial else 22, 10 if radial else 8)
        projectile.center = self.rect.center
        length = math.hypot(direction_x, direction_y) or 1.0
        speed = self.bullet_speed
        return {
            "rect": projectile,
            "vx": (direction_x / length) * speed,
            "vy": (direction_y / length) * speed,
            "color": self.weapon_color,
            "damage": max(1, round(self.weapon_damage * self.ability.attack_multiplier)),
        }

    def shoot(self) -> list[dict]:
        """Delegate firing behaviour to the selected Strategy."""
        return self.shooting_strategy.activate(self)

    def update(self, screen_rect: pygame.Rect) -> list[dict]:
        """Advance timers and projectiles; return bullets created automatically."""
        self.shot_cooldown = max(0, self.shot_cooldown - 1)
        self.lightning_cooldown = max(0, self.lightning_cooldown - 1)
        self.lightning_timer = max(0, self.lightning_timer - 1)
        self.burst_timer = max(0, self.burst_timer - 1)
        self.ability.update()

        new_bullets = self.shooting_strategy.update(self, self.trigger_held)
        for bullet in self.bullets:
            bullet["rect"].x += round(bullet["vx"])
            bullet["rect"].y += round(bullet["vy"])
        self.bullets = [bullet for bullet in self.bullets if screen_rect.colliderect(bullet["rect"])]
        return new_bullets
