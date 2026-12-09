from enum import Enum, auto
import pygame
from .character import Stickman
from .props import FallingProp, Ball
from .effects import Effects
from .settings import WIDTH, HEIGHT, GROUND_Y, FRAME, WHITE, ACCENT


class Stage(Enum):
    FALLING = auto()
    COLLAPSE = auto()
    LYING_WAIT = auto()
    PROP_DROP = auto()
    PROP_BOUNCE = auto()
    SIT_UP = auto()
    SCRATCH = auto()
    GUARD = auto()
    BALL = auto()
    CELEBRATE = auto()
    FINALE = auto()
    STUNNED = auto()
    EXIT = auto()
    SLEEP = auto()


class Scene:
    def __init__(self):
        self.reset()

    def reset(self):
        self.stage = Stage.FALLING
        self.timer = 0.0
        self.character = Stickman(WIDTH * 0.66, GROUND_Y)
        self.prop = None
        self.ball = None
        self.effects = Effects()
        self.pointer = None
        self.shot_line = None
        self.ball_shot = False
        self.face_latched = False
        self.exit_x = self.character.x
        self.message = ""

    def transition(self, stage):
        self.stage = stage
        self.timer = 0.0

    def update(self, dt, tracker=None, force_finale=False):
        self.timer += dt
        self.effects.update(dt)
        if self.shot_line is not None:
            origin, target, remaining = self.shot_line
            remaining -= dt
            self.shot_line = (origin, target, remaining) if remaining > 0 else None
        if tracker and tracker.pointer:
            self.pointer = (tracker.pointer[0] * WIDTH, tracker.pointer[1] * HEIGHT)

        if self.stage == Stage.FALLING:
            self.character.update(dt)
            if self.character.pose == "collapse":
                self.transition(Stage.COLLAPSE)
        elif self.stage == Stage.COLLAPSE:
            self.character.update(dt)
            if self.character.pose == "lying":
                self.transition(Stage.LYING_WAIT)
        elif self.stage == Stage.LYING_WAIT:
            # Deliberately static: no idle breathing, wobble or jitter.
            if self.timer >= 3.0:
                self.prop = FallingProp(self.character.x - 70, -35)
                self.transition(Stage.PROP_DROP)
        elif self.stage in (Stage.PROP_DROP, Stage.PROP_BOUNCE):
            self.prop.update(dt, GROUND_Y, (self.character.x - 94, GROUND_Y - 37))
            if self.prop.bounce_done:
                self.stage = Stage.PROP_BOUNCE
            if self.prop.settled:
                self.transition(Stage.SIT_UP)
        elif self.stage == Stage.SIT_UP:
            self.character.set_pose("sit")
            self.character.update(dt)
            if self.timer >= 1.35:
                self.transition(Stage.SCRATCH)
        elif self.stage == Stage.SCRATCH:
            self.character.set_pose("sit")
            self.character.update(dt)
            if self.timer >= 2.6:
                self.character.set_pose("guard")
                self.transition(Stage.GUARD)
        elif self.stage == Stage.GUARD:
            self.character.set_pose("guard")
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.update(dt)
            if self.timer >= 1.6:
                self.ball = Ball(self.character.x + 45, GROUND_Y - 82)
                self.transition(Stage.BALL)
        elif self.stage == Stage.BALL:
            self.character.set_pose("guard")
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.update(dt)
            self.ball.update(dt, GROUND_Y)
            pinched = bool(tracker and tracker.pinch)
            if not self.ball.dropped and (pinched or self.timer >= 1.8):
                self.ball.drop()
                origin = (int(self.character.x + 51), int(self.character.hip_y - 138))
                self.shot_line = (origin, (int(self.ball.x), int(self.ball.y)), 0.18)
                self.ball_shot = True
                self.effects.burst(self.ball.x, self.ball.y, 18, ACCENT)
            if self.ball.dropped and self.ball.y >= GROUND_Y - self.ball.radius - 1:
                if not self.ball.hit:
                    self.ball.hit = True
                    self.effects.burst(self.ball.x, self.ball.y, 24, WHITE)
                if self.timer >= 2.7:
                    self.character.set_pose("celebrate")
                    self.transition(Stage.CELEBRATE)
        elif self.stage == Stage.CELEBRATE:
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.set_pose("celebrate")
            self.character.update(dt)
            if self.timer >= 1.1:
                self.transition(Stage.FINALE)
        elif self.stage == Stage.FINALE:
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.set_pose("guard")
            self.character.update(dt)
            if force_finale or (tracker and tracker.face_detected):
                if not self.face_latched:
                    self.face_latched = True
                    origin = (int(self.character.x + 42), int(self.character.hip_y - 82))
                    self.effects.start_finale((WIDTH // 2, HEIGHT // 2), origin=origin)
                    self.transition(Stage.STUNNED)
            elif self.timer >= 8.0:
                self.message = "SHOW YOUR FACE OR PRESS F"
        elif self.stage == Stage.STUNNED:
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.set_pose("stunned")
            self.character.update(dt)
            if self.timer >= 1.35:
                self.transition(Stage.EXIT)
        elif self.stage == Stage.EXIT:
            if self.prop:
                self.prop.attach_to_hand(self.character.x + 105, self.character.hip_y - 65)
            self.character.set_pose("guard")
            self.exit_x += 280 * dt
            self.character.x = self.exit_x
            if self.exit_x > WIDTH + 180:
                self.character.visible = True
                self.character.set_pose("sleep")
                self.transition(Stage.SLEEP)
        elif self.stage == Stage.SLEEP:
            self.character.x = WIDTH + 65
            self.character.hip_y = GROUND_Y - 15
            self.character.set_pose("sleep")
            self.character.update(dt)

    def draw(self, screen, tracker=None):
        screen.fill((143, 146, 150))
        pygame.draw.rect(screen, FRAME, (22, 22, WIDTH - 44, HEIGHT - 44), 5)
        pygame.draw.line(screen, FRAME, (26, GROUND_Y + 24), (WIDTH - 26, GROUND_Y + 24), 5)
        pygame.draw.line(screen, (165, 168, 172), (28, GROUND_Y + 29), (WIDTH - 28, GROUND_Y + 29), 2)
        if self.prop:
            self.prop.draw(screen)
        if self.ball:
            self.ball.draw(screen)
        self.character.draw(screen)
        self.effects.draw(screen)
        if self.shot_line is not None:
            origin, target, _ = self.shot_line
            pygame.draw.line(screen, ACCENT, origin, target, 4)
            pygame.draw.circle(screen, WHITE, target, 5)
        self._draw_hud(screen)
        if self.pointer:
            pygame.draw.circle(screen, ACCENT, (int(self.pointer[0]), int(self.pointer[1])), 9, 2)
            pygame.draw.circle(screen, WHITE, (int(self.pointer[0]), int(self.pointer[1])), 2)
        if tracker and tracker.show_preview and tracker.frame is not None:
            self._draw_camera(screen, tracker.frame)

    def _draw_hud(self, screen):
        font = pygame.font.SysFont("arial", 16, bold=True)
        small = pygame.font.SysFont("arial", 13)
        text = font.render(self.stage.name.replace("_", " "), True, WHITE)
        screen.blit(text, (42, 39))
        hint = small.render("R  RESTART     C  CAMERA     F  FINALE     ESC  QUIT", True, (225, 226, 228))
        screen.blit(hint, (42, HEIGHT - 62))
        if self.stage == Stage.FINALE:
            prompt = small.render("FACE DETECTION: waiting for camera / press F", True, ACCENT)
            screen.blit(prompt, (42, 62))

    def _draw_camera(self, screen, frame):
        import cv2
        size = (240, 180)
        preview = cv2.cvtColor(cv2.resize(frame, size), cv2.COLOR_BGR2RGB)
        surface = pygame.surfarray.make_surface(preview.swapaxes(0, 1))
        x, y = WIDTH - size[0] - 42, 42
        pygame.draw.rect(screen, WHITE, (x - 3, y - 3, size[0] + 6, size[1] + 6), 2)
        screen.blit(surface, (x, y))
