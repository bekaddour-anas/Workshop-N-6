# 2D Fighter Game -structural- Design Patterns

This project combines the three creational patterns from the original version with three behavioural patterns:

## Creational patterns

1. **Factory Method** (`models/monster_factory.py`)
   - `MonsterCreator` declares `create_monster()`.
   - Concrete creators create Zombies, Dragons, and Robots. During gameplay use **1**, **2**, and **3** to spawn them.

2. **Abstract Factory** (`models/world_factory.py`)
   - `WorldAbstractFactory` creates compatible families of backgrounds, monsters, weapons, and rewards.
   - `FantasyWorldFactory` creates the fantasy family; `SpaceWorldFactory` creates the space family.

3. **Builder** (`models/level_builder.py`)
   - `LevelBuilder` and `LevelDirector` construct the levels step by step, including their background, weapon, monsters, rewards, and positions.

## Behavioural patterns added

4. **Strategy** (`models/shooting_strategies.py`)
   - `SingleShotStrategy`: one projectile for each press.
   - `BurstFireStrategy`: three projectiles in a short burst.
   - `RapidFireStrategy`: continuous shots while **SPACE** is held.
   - `CircularFireStrategy`: eight projectiles distributed around the player.
   - `PlayerModel` delegates shooting to the selected strategy; the controller can switch strategies without changing the player code.

5. **Observer** (`models/shooting_events.py`, `views/shooting_observers.py`)
   - `ShootingEventManager` is the Subject.
   - `AmmoSystem` observes shooting events and decreases the ammunition count.
   - `InfoPanelObserver` updates the HUD message.
   - `ShootingSoundObserver` in the view layer plays the shooting sound.
   - New observers can subscribe without modifying the shooting strategies.

6. **Decorator** (`models/player_abilities.py`)
   - `InvincibilityDecorator` temporarily protects the player from damage for **60 seconds** after a reward is collected.
   - `SpeedBoostDecorator` and `AttackPowerDecorator` demonstrate how further temporary abilities can be added and stacked in the same way.
   - The active ability and remaining time are shown in the HUD.

## Controls

- **Arrows / WASD / ZQSD:** Move
- **SPACE:** Shoot; hold it for continuous Rapid Fire
- **E:** Lightning ability
- **X:** Reload ammunition
- **4 / Numpad 4:** Select Single Shot
- **5 / Numpad 5:** Select Burst Fire (3 shots)
- **6 / Numpad 6:** Select Rapid Fire
- **7 / Numpad 7:** Select Circular Fire (8 directions)
- The selected mode is displayed in the HUD; press **SPACE** to shoot with that mode.
- **1 / 2 / 3:** Spawn Zombie / Dragon / Robot (Factory Method)
- **N:** Switch between Fantasy World and Space World
- **R:** Restart after Game Over
- **ESC:** Quit

## Run

```bash
python -m pip install pygame
python main.py
```

The game uses the existing image and audio assets in `assets/`.
