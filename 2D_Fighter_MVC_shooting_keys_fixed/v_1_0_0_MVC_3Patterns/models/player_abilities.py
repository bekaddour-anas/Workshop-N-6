"""Decorator pattern: temporary abilities wrap the player's base ability profile."""
from __future__ import annotations
import math


class PlayerAbility:
    """Component defining the default player capabilities."""

    speed_multiplier = 1.0
    attack_multiplier = 1.0
    is_invincible = False

    def update(self) -> None:
        pass

    def refresh_invincibility(self, duration_frames: int) -> bool:
        return False

    @property
    def invincibility_seconds_remaining(self) -> int:
        return 0

    @property
    def speed_boost_seconds_remaining(self) -> int:
        return 0

    @property
    def attack_boost_seconds_remaining(self) -> int:
        return 0


class BasicPlayerAbility(PlayerAbility):
    """Unmodified player abilities."""


class PlayerAbilityDecorator(PlayerAbility):
    """Base decorator that forwards behaviour to another ability component."""

    def __init__(self, wrapped: PlayerAbility, duration_frames: int) -> None:
        self._wrapped = wrapped
        self.remaining_frames = max(0, duration_frames)
        self.duration_frames = max(0, duration_frames)

    @property
    def speed_multiplier(self) -> float:
        return self._wrapped.speed_multiplier

    @property
    def attack_multiplier(self) -> float:
        return self._wrapped.attack_multiplier

    @property
    def is_invincible(self) -> bool:
        return self._wrapped.is_invincible

    def update(self) -> None:
        self._wrapped.update()
        if self.remaining_frames > 0:
            self.remaining_frames -= 1

    def refresh_invincibility(self, duration_frames: int) -> bool:
        return self._wrapped.refresh_invincibility(duration_frames)

    @property
    def invincibility_seconds_remaining(self) -> int:
        return self._wrapped.invincibility_seconds_remaining

    @property
    def speed_boost_seconds_remaining(self) -> int:
        return self._wrapped.speed_boost_seconds_remaining

    @property
    def attack_boost_seconds_remaining(self) -> int:
        return self._wrapped.attack_boost_seconds_remaining


class InvincibilityDecorator(PlayerAbilityDecorator):
    """Temporarily prevents the player from losing health."""

    @property
    def is_invincible(self) -> bool:
        return self.remaining_frames > 0 or self._wrapped.is_invincible

    def refresh_invincibility(self, duration_frames: int) -> bool:
        self.remaining_frames = max(self.remaining_frames, duration_frames)
        return True

    @property
    def invincibility_seconds_remaining(self) -> int:
        own = math.ceil(self.remaining_frames / 60)
        return max(own, self._wrapped.invincibility_seconds_remaining)


class SpeedBoostDecorator(PlayerAbilityDecorator):
    """Temporarily increases the player's movement speed."""

    def __init__(self, wrapped: PlayerAbility, duration_frames: int, multiplier: float = 1.5) -> None:
        super().__init__(wrapped, duration_frames)
        self.multiplier = max(1.0, multiplier)

    @property
    def speed_multiplier(self) -> float:
        if self.remaining_frames > 0:
            return self._wrapped.speed_multiplier * self.multiplier
        return self._wrapped.speed_multiplier

    @property
    def speed_boost_seconds_remaining(self) -> int:
        own = math.ceil(self.remaining_frames / 60)
        return max(own, self._wrapped.speed_boost_seconds_remaining)


class AttackPowerDecorator(PlayerAbilityDecorator):
    """Temporarily increases the damage dealt by the player's projectiles."""

    def __init__(self, wrapped: PlayerAbility, duration_frames: int, multiplier: float = 2.0) -> None:
        super().__init__(wrapped, duration_frames)
        self.multiplier = max(1.0, multiplier)

    @property
    def attack_multiplier(self) -> float:
        if self.remaining_frames > 0:
            return self._wrapped.attack_multiplier * self.multiplier
        return self._wrapped.attack_multiplier

    @property
    def attack_boost_seconds_remaining(self) -> int:
        own = math.ceil(self.remaining_frames / 60)
        return max(own, self._wrapped.attack_boost_seconds_remaining)
