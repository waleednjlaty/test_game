import math
import random
import pygame
from .settings import WHITE, ACCENT


class Particle:
    def __init__(self, x, y, color=ACCENT):
        angle = random.random() * math.tau
        speed = random.uniform(80, 420)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.life = random.uniform(0.35, 0.9)
        self.max_life = self.life
        self.color = color
        self.size = random.randint(2, 6)

    def update(self, dt):
        self.life -= dt
        self.vy += 480 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, surface):
        if self.life > 0:
            radius = max(1, int(self.size * self.life / self.max_life))
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), radius)


class Effects:
    def __init__(self):
        self.particles = []
        self.crack = False
        self.crack_time = 0.0
        self.explosion_time = 0.0
        self.explosion_center = (550, 330)
        self.shot_origin = None

    def burst(self, x, y, count=35, color=ACCENT):
        self.particles.extend(Particle(x, y, color) for _ in range(count))

    def start_finale(self, center, origin=None):
        self.crack = True
        self.crack_time = 0.0
        self.explosion_time = 0.0
        self.explosion_center = center
        self.shot_origin = origin
        self.burst(*center, count=70, color=WHITE)
        self.burst(*center, count=45, color=ACCENT)

    def update(self, dt):
        self.crack_time += dt if self.crack else 0
        self.explosion_time += dt if self.crack else 0
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)
        if self.crack:
            cx, cy = self.explosion_center
            if self.shot_origin and self.explosion_time < 0.16:
                pygame.draw.line(surface, ACCENT, self.shot_origin, (cx, cy), 5)
            paths = [
                [(cx, cy), (cx - 48, cy - 62), (cx - 82, cy - 118)],
                [(cx, cy), (cx + 34, cy - 70), (cx + 94, cy - 130)],
                [(cx, cy), (cx + 60, cy - 12), (cx + 138, cy - 30)],
                [(cx, cy), (cx + 28, cy + 74), (cx + 92, cy + 130)],
                [(cx, cy), (cx - 48, cy + 54), (cx - 112, cy + 112)],
                [(cx, cy), (cx - 72, cy + 4), (cx - 144, cy + 24)],
                [(cx - 48, cy - 62), (cx - 70, cy - 96), (cx - 58, cy - 136)],
                [(cx + 34, cy - 70), (cx + 68, cy - 94), (cx + 72, cy - 138)],
            ]
            for path in paths:
                pygame.draw.lines(surface, WHITE, False, path, 3)
            radius = int(min(150, self.explosion_time * 420))
            if 0 < self.explosion_time < 0.7:
                pygame.draw.circle(surface, WHITE, (cx, cy), radius, 3)
