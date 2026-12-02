"""Small unit tests for the three behavioural patterns (no display required)."""
import unittest

from models.player_abilities import (
    AttackPowerDecorator,
    BasicPlayerAbility,
    InvincibilityDecorator,
    SpeedBoostDecorator,
)
from models.shooting_events import (
    AmmoSystem,
    InfoPanelObserver,
    ShootingEvent,
    ShootingEventManager,
)
from models.shooting_strategies import (
    BurstFireStrategy,
    CircularFireStrategy,
    RapidFireStrategy,
    SingleShotStrategy,
)


class DummyPlayer:
    """Minimal player double used to test strategies without initializing Pygame."""

    def __init__(self):
        self.ammo_system = AmmoSystem(60)
        self.shot_cooldown = 0
        self.burst_remaining = 0
        self.burst_timer = 0
        self.trigger_held = False
        self.facing_right = True

    def create_projectile(self, dx, dy, radial=False):
        return {"direction": (dx, dy), "radial": radial}


class ObserverPatternTests(unittest.TestCase):
    def test_ammo_and_information_observers_receive_shooting_event(self):
        ammo = AmmoSystem(60)
        info = InfoPanelObserver(ammo)
        subject = ShootingEventManager()
        subject.subscribe(ammo)
        subject.subscribe(info)

        subject.notify(ShootingEvent(3, "Burst Fire"))

        self.assertEqual(ammo.ammo, 57)
        self.assertIn("Ammo: 57/60", info.message)


class StrategyPatternTests(unittest.TestCase):
    def setUp(self):
        self.player = DummyPlayer()

    def test_single_shot_fires_one_projectile(self):
        self.assertEqual(len(SingleShotStrategy().activate(self.player)), 1)

    def test_burst_fire_fires_three_projectiles_over_time(self):
        strategy = BurstFireStrategy()
        total = len(strategy.activate(self.player))
        self.player.burst_timer = 0
        total += len(strategy.update(self.player, False))
        self.player.burst_timer = 0
        total += len(strategy.update(self.player, False))
        self.assertEqual(total, 3)

    def test_rapid_fire_repeats_while_trigger_is_held(self):
        strategy = RapidFireStrategy()
        first = strategy.activate(self.player)
        self.player.shot_cooldown = 0
        next_shot = strategy.update(self.player, True)
        self.assertEqual(len(first), 1)
        self.assertEqual(len(next_shot), 1)
        self.assertEqual(strategy.update(self.player, False), [])

    def test_circular_fire_creates_eight_projectiles(self):
        self.assertEqual(len(CircularFireStrategy().activate(self.player)), 8)


class DecoratorPatternTests(unittest.TestCase):
    def test_timed_abilities_can_be_stacked_and_expire(self):
        ability = InvincibilityDecorator(BasicPlayerAbility(), duration_frames=3)
        ability = SpeedBoostDecorator(ability, duration_frames=5, multiplier=1.5)
        ability = AttackPowerDecorator(ability, duration_frames=5, multiplier=2.0)

        self.assertTrue(ability.is_invincible)
        self.assertEqual(ability.speed_multiplier, 1.5)
        self.assertEqual(ability.attack_multiplier, 2.0)

        for _ in range(3):
            ability.update()

        self.assertFalse(ability.is_invincible)
        self.assertEqual(ability.speed_multiplier, 1.5)
        self.assertEqual(ability.attack_multiplier, 2.0)


if __name__ == "__main__":
    unittest.main()
