"""Strategy pattern: interchangeable shooting behaviours."""
from __future__ import annotations
from abc import ABC, abstractmethod
import math


class ShootingStrategy(ABC):
    name = "Single Shot"

    @abstractmethod
    def activate(self, player) -> list[dict]:
        """Handle a new press of the shooting key."""
        raise NotImplementedError

    def update(self, player, trigger_held: bool) -> list[dict]:
        """Produce additional projectiles during a game update, if needed."""
        return []


class SingleShotStrategy(ShootingStrategy):
    name = "Single Shot"

    def activate(self, player) -> list[dict]:
        if player.shot_cooldown > 0 or not player.ammo_system.can_fire(1):
            return []
        player.shot_cooldown = 16
        return [player.create_projectile(1 if player.facing_right else -1, 0)]


class BurstFireStrategy(ShootingStrategy):
    """Fires three projectiles with a short delay between them."""
    name = "Burst Fire"
    BURST_SIZE = 3
    SHOT_GAP_FRAMES = 5

    def activate(self, player) -> list[dict]:
        if player.shot_cooldown > 0 or player.burst_remaining > 0:
            return []
        if not player.ammo_system.can_fire(1):
            return []
        player.burst_remaining = self.BURST_SIZE - 1
        player.burst_timer = self.SHOT_GAP_FRAMES
        return [player.create_projectile(1 if player.facing_right else -1, 0)]

    def update(self, player, trigger_held: bool) -> list[dict]:
        if player.burst_remaining <= 0 or player.burst_timer > 0:
            return []
        if not player.ammo_system.can_fire(1):
            player.burst_remaining = 0
            return []
        player.burst_remaining -= 1
        player.burst_timer = self.SHOT_GAP_FRAMES
        if player.burst_remaining == 0:
            player.shot_cooldown = 18
        return [player.create_projectile(1 if player.facing_right else -1, 0)]


class RapidFireStrategy(ShootingStrategy):
    """Fires repeatedly while SPACE is held."""
    name = "Rapid Fire"
    SHOT_INTERVAL_FRAMES = 5

    def activate(self, player) -> list[dict]:
        player.trigger_held = True
        # Fire the first projectile immediately; subsequent ones are emitted by update().
        if player.shot_cooldown > 0 or not player.ammo_system.can_fire(1):
            return []
        player.shot_cooldown = self.SHOT_INTERVAL_FRAMES
        return [player.create_projectile(1 if player.facing_right else -1, 0)]

    def update(self, player, trigger_held: bool) -> list[dict]:
        if not trigger_held or player.shot_cooldown > 0:
            return []
        if not player.ammo_system.can_fire(1):
            return []
        player.shot_cooldown = self.SHOT_INTERVAL_FRAMES
        return [player.create_projectile(1 if player.facing_right else -1, 0)]


class CircularFireStrategy(ShootingStrategy):
    """Fires eight projectiles evenly around the player."""
    name = "Circular Fire"
    PROJECTILE_COUNT = 8

    def activate(self, player) -> list[dict]:
        if player.shot_cooldown > 0 or not player.ammo_system.can_fire(self.PROJECTILE_COUNT):
            return []
        player.shot_cooldown = 32
        projectiles = []
        for index in range(self.PROJECTILE_COUNT):
            angle = (2 * math.pi * index) / self.PROJECTILE_COUNT
            projectiles.append(
                player.create_projectile(math.cos(angle), math.sin(angle), radial=True)
            )
        return projectiles


SHOOTING_STRATEGIES = {
    "single": SingleShotStrategy,
    "burst": BurstFireStrategy,
    "rapid": RapidFireStrategy,
    "circular": CircularFireStrategy,
}


def create_shooting_strategy(strategy_name: str) -> ShootingStrategy:
    try:
        return SHOOTING_STRATEGIES[strategy_name.lower()]()
    except KeyError as exc:
        supported = ", ".join(SHOOTING_STRATEGIES)
        raise ValueError(f"Unknown shooting strategy '{strategy_name}'. Choose: {supported}") from exc
