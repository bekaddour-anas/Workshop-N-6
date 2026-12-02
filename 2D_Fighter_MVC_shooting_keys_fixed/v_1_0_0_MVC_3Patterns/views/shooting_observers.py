"""Presentation-side observer for shooting events."""


class ShootingSoundObserver:
    """Sound-system observer: plays the shooting sound when notified."""

    def __init__(self, game_view) -> None:
        self.game_view = game_view

    def on_shooting_event(self, event) -> None:
        self.game_view.play_sound("shoot")
