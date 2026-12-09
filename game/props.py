import math
import pygame
from .physics import Body, advance
from .settings import BLACK, WHITE, ACCENT


class FallingProp:
    """A simplified fictional prop used for the animated impact gag."""

    def __init__(self, x, y=-80):
        self.body = Body(x, y, radius=13)
        self.state = "falling"
        self.bounce_done = False

    @property
    def settled(self):
        return self.state == "settled"

    def update(self, dt, floor_y, head_point):
        if self.state == "falling":
            if not self.bounce_done and self.body.y >= head_point[1] - 12 and self.body.vy > 0:
                if abs(self.body.x - head_point[0]) < 42:
                    self.body.vx = 185
                    self.body.vy = -430
                    self.body.angular_velocity = 2.0
                    self.bounce_done = True
                    self.state = "bouncing"
            advance(self.body, dt, floor_y - 7, gravity=1050, restitution=0.18)
        elif self.state == "bouncing":
            advance(self.body, dt, floor_y - 7, gravity=1050, restitution=0.12)
        if self.bounce_done and self.body.resting:
            self.state = "settled"
            self.body.angle = 0.0

    def draw(self, surface):
        x, y = int(self.body.x), int(self.body.y)
        layer = pygame.Surface((130, 54), pygame.SRCALPHA)
        pygame.draw.rect(layer, BLACK, (10, 18, 108, 18), border_radius=5)
        pygame.draw.rect(layer, (95, 98, 102), (16, 21, 96, 12), border_radius=3)
        pygame.draw.rect(layer, BLACK, (72, 12, 28, 8), border_radius=2)
        pygame.draw.rect(layer, ACCENT, (24, 21, 13, 12), border_radius=2)
        pygame.draw.rect(layer, WHITE, (42, 23, 24, 3), border_radius=1)
        rotated = pygame.transform.rotate(layer, -math.degrees(self.body.angle))
        surface.blit(rotated, rotated.get_rect(center=(x, y)))


class Ball:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = 0.0, 0.0
        self.radius = 18
        self.active = True
        self.dropped = False
        self.hit = False

    def drop(self):
        if not self.dropped:
            self.dropped = True
            self.vx, self.vy = -150.0, -180.0

    def update(self, dt, floor_y):
        if not self.active or not self.dropped:
            return
        self.vy += 1000 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y + self.radius >= floor_y:
            self.y = floor_y - self.radius
            self.vy = -abs(self.vy) * 0.22
            self.vx *= 0.78
            if abs(self.vy) < 28:
                self.vy = 0
                self.vx = 0

    def draw(self, surface):
        if not self.active:
            return
        pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), self.radius + 3)
        pygame.draw.circle(surface, ACCENT, (int(self.x), int(self.y)), self.radius)
        pygame.draw.arc(surface, WHITE, (self.x - 11, self.y - 11, 22, 22), 0.2, 2.4, 3)
