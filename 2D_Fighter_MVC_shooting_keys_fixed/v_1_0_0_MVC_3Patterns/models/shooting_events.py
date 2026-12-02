"""Observer pattern for events produced by the shooting system."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ShootingEvent:
    """Information shared with every observer after a successful shot."""
    bullets_fired: int
    strategy_name: str


class ShootingObserver(Protocol):
    def on_shooting_event(self, event: ShootingEvent) -> None:
        """React to a successful shooting action."""


class ShootingEventManager:
    """Subject: keeps observers and notifies them about shooting events."""

    def __init__(self) -> None:
        self._observers: list[ShootingObserver] = []

    def subscribe(self, observer: ShootingObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: ShootingObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: ShootingEvent) -> None:
        # Work on a copy so observers can safely subscribe/unsubscribe while notified.
        for observer in tuple(self._observers):
            observer.on_shooting_event(event)


class AmmoSystem:
    """Observer that consumes ammunition whenever bullets are fired."""

    def __init__(self, magazine_capacity: int = 60) -> None:
        self.magazine_capacity = magazine_capacity
        self.ammo = magazine_capacity

    def can_fire(self, number_of_bullets: int = 1) -> bool:
        return number_of_bullets > 0 and self.ammo >= number_of_bullets

    def on_shooting_event(self, event: ShootingEvent) -> None:
        self.ammo = max(0, self.ammo - event.bullets_fired)

    def reload(self) -> None:
        self.ammo = self.magazine_capacity


class InfoPanelObserver:
    """Observer that updates the message displayed in the game's information panel."""

    def __init__(self, ammo_system: AmmoSystem) -> None:
        self.ammo_system = ammo_system
        self.message = ""
        self.message_frames = 0

    def on_shooting_event(self, event: ShootingEvent) -> None:
        self.show_message(
            f"{event.strategy_name}: {event.bullets_fired} shot(s) | "
            f"Ammo: {self.ammo_system.ammo}/{self.ammo_system.magazine_capacity}",
            frames=150,
        )

    def show_message(self, message: str, frames: int = 150) -> None:
        self.message = message
        self.message_frames = frames

    def update(self) -> None:
        if self.message_frames > 0:
            self.message_frames -= 1
        elif self.message:
            self.message = ""
