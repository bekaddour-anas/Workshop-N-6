"""Controller: input, model updates, and presentation coordination."""
import pygame
from settings import WIDTH, HEIGHT, FPS, CAPTION
from models.game_model import GameModel
from views.game_view import GameView
from views.shooting_observers import ShootingSoundObserver


class GameController:
    @staticmethod
    def _shooting_strategy_from_event(event) -> str | None:
        """Resolve top-row, numeric-keypad, and Arabic-layout digit keys."""
        key_to_strategy = {
            pygame.K_4: "single",
            pygame.K_5: "burst",
            pygame.K_6: "rapid",
            pygame.K_7: "circular",
            # Also accept the numeric keypad (Num Lock enabled).
            getattr(pygame, "K_KP4", -1004): "single",
            getattr(pygame, "K_KP5", -1005): "burst",
            getattr(pygame, "K_KP6", -1006): "rapid",
            getattr(pygame, "K_KP7", -1007): "circular",
        }
        strategy = key_to_strategy.get(event.key)
        if strategy is not None:
            return strategy

        # Some keyboard layouts report the typed digit through event.unicode
        # rather than the expected physical key constant.
        unicode_to_strategy = {
            "4": "single", "٤": "single", "۴": "single",
            "5": "burst", "٥": "burst", "۵": "burst",
            "6": "rapid", "٦": "rapid", "۶": "rapid",
            "7": "circular", "٧": "circular", "۷": "circular",
        }
        return unicode_to_strategy.get(getattr(event, "unicode", ""))

    def __init__(self) -> None:
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(CAPTION)
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)

        # Observer pattern: the sound system subscribes to shooting events.
        self.shooting_sound_observer = ShootingSoundObserver(self.view)
        self.model.shooting_events.subscribe(self.shooting_sound_observer)
        self.view.start_music()

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                self.model.stop_shooting()
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if event.key == pygame.K_n:
                    self.model.switch_world_level()
                    continue

                if not self.model.game_over:
                    selected_strategy = self._shooting_strategy_from_event(event)
                    if selected_strategy is not None:
                        self.model.set_shooting_strategy(selected_strategy)
                        continue

                    if event.key == pygame.K_SPACE:
                        self.model.shoot()
                    elif event.key == pygame.K_e:
                        if self.model.player.cast_lightning():
                            self.view.play_sound("lightning")
                    elif event.key == pygame.K_x:
                        self.model.reload_ammo()
                    # Factory Method: create Zombie, Dragon, or Robot on demand.
                    elif event.key == pygame.K_1:
                        self.model.spawn_monster_on_demand("zombie")
                    elif event.key == pygame.K_2:
                        self.model.spawn_monster_on_demand("dragon")
                    elif event.key == pygame.K_3:
                        self.model.spawn_monster_on_demand("robot")
                elif event.key == pygame.K_r:
                    self.model.reset()
                    self.view.start_music()
        return True

    def get_movement_input(self) -> tuple[int, int]:
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a] or keys[pygame.K_q])
        dy = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_z])
        return dx, dy

    def run(self) -> None:
        running = True
        while running:
            self.clock.tick(FPS)
            running = self.handle_events()
            dx, dy = self.get_movement_input()
            was_over = self.model.game_over
            self.model.update(dx, dy)
            for sound_event in self.model.events:
                self.view.play_sound(sound_event)
            if self.model.game_over and not was_over:
                self.view.stop_music()
            self.view.render(self.model)
        pygame.quit()
