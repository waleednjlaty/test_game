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
        self.held = False

    @property
    def settled(self):
        return self.state == "settled"

    def attach_to_hand(self, x, y):
        self.held = True
        self.body.x, self.body.y = float(x), float(y)
        self.body.vx = self.body.vy = 0.0
        self.body.angular_velocity = 0.0
        self.body.angle = 0.0
        self.body.resting = True
        self.state = "held"

    def update(self, dt, floor_y, head_point):
        if self.held:
            return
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
        # A compact AKM-inspired cartoon silhouette; deliberately decorative.
        x, y = int(self.body.x), int(self.body.y)
        layer = pygame.Surface((156, 74), pygame.SRCALPHA)
        pygame.draw.rect(layer, BLACK, (8, 29, 42, 13), border_radius=3)       # stock
        pygame.draw.rect(layer, BLACK, (43, 24, 62, 22), border_radius=4)      # receiver
        pygame.draw.rect(layer, (95, 98, 102), (49, 28, 50, 13), border_radius=2)
        pygame.draw.rect(layer, BLACK, (101, 30, 45, 7), border_radius=2)      # barrel
        pygame.draw.rect(layer, BLACK, (140, 27, 8, 13), border_radius=1)     # muzzle
        pygame.draw.rect(layer, ACCENT, (57, 29, 11, 12), border_radius=2)
        pygame.draw.rect(layer, WHITE, (73, 31, 23, 3), border_radius=1)
        pygame.draw.polygon(layer, BLACK, [(72, 44), (92, 44), (100, 66), (87, 68), (78, 51)])
        pygame.draw.polygon(layer, BLACK, [(101, 43), (118, 44), (123, 61), (116, 65), (106, 49)])
        pygame.draw.line(layer, WHITE, (17, 34), (42, 34), 2)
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
