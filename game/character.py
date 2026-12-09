import math
import pygame
from .geometry import lerp, smoothstep
from .settings import BLACK, WHITE


class Stickman:
    """Procedural skeletal stickman. The hip is the root for seated poses."""

    def __init__(self, x, ground_y):
        self.x = float(x)
        self.ground_y = float(ground_y)
        self.hip_y = -130.0
        self.fall_angle = -0.10
        self.pose = "fall"
        self.pose_time = 0.0
        self.scratch_phase = 0.0
        self.visible = True

    def set_pose(self, pose):
        if self.pose != pose:
            self.pose = pose
            self.pose_time = 0.0

    def update(self, dt):
        self.pose_time += dt
        if self.pose == "fall":
            self.hip_y += 820.0 * dt
            self.fall_angle = min(0.22, self.fall_angle + 0.30 * dt)
            if self.hip_y >= self.ground_y - 15:
                self.hip_y = self.ground_y - 15
                self.set_pose("collapse")
        elif self.pose == "collapse":
            self.fall_angle = lerp(self.fall_angle, math.pi / 2, min(1, dt * 5))
            if self.pose_time >= 0.62:
                self.set_pose("lying")
        elif self.pose == "sit":
            self.scratch_phase += dt * 8.0

    def draw(self, surface):
        if not self.visible:
            return
        hip = (int(self.x), int(self.hip_y))
        if self.pose in ("fall", "collapse"):
            if self.pose == "collapse":
                p = smoothstep(self.pose_time / 0.62)
                angle = lerp(-0.15, math.pi / 2, p)
            else:
                angle = self.fall_angle
            self._draw_falling(surface, hip, angle)
        elif self.pose in ("lying", "sleep"):
            self._draw_lying(surface, hip, sleeping=self.pose == "sleep")
        elif self.pose == "sit":
            self._draw_sitting(surface, hip)
        elif self.pose in ("guard", "celebrate", "stunned"):
            self._draw_guard(surface, hip, celebrate=self.pose == "celebrate")
            if self.pose == "stunned":
                head = (int(self.x - 12), int(self.hip_y - 96))
                for dx, dy in ((-25, -12), (0, -28), (24, -10)):
                    center = (head[0] + dx, head[1] + dy)
                    pygame.draw.circle(surface, WHITE, center, 5, 2)
                    pygame.draw.line(surface, WHITE, (center[0] - 7, center[1]), (center[0] + 7, center[1]), 2)
                    pygame.draw.line(surface, WHITE, (center[0], center[1] - 7), (center[0], center[1] + 7), 2)

    def _line(self, surface, a, b, width=9):
        a = (int(a[0]), int(a[1]))
        b = (int(b[0]), int(b[1]))
        pygame.draw.line(surface, BLACK, a, b, width)
        pygame.draw.circle(surface, BLACK, a, width // 2)
        pygame.draw.circle(surface, BLACK, b, width // 2)

    def _head(self, surface, center, radius=18):
        center = (int(center[0]), int(center[1]))
        pygame.draw.circle(surface, BLACK, center, radius + 3)
        pygame.draw.circle(surface, WHITE, center, radius)
        pygame.draw.circle(surface, BLACK, (center[0] - 6, center[1] - 2), 2)
        pygame.draw.circle(surface, BLACK, (center[0] + 4, center[1] - 2), 2)

    def _draw_falling(self, surface, hip, angle):
        torso = (hip[0] + math.sin(angle) * 70, hip[1] - math.cos(angle) * 70)
        head = (torso[0] - math.sin(angle) * 19, torso[1] - math.cos(angle) * 19)
        self._line(surface, hip, torso, 12)
        self._head(surface, head)
        for side in (-1, 1):
            shoulder = (torso[0] + side * 3, torso[1] + 8)
            elbow = (shoulder[0] + side * 28, shoulder[1] + 24)
            hand = (elbow[0] + side * 20, elbow[1] + 22)
            knee = (hip[0] + side * 24, hip[1] + 36)
            foot = (knee[0] + side * 20, knee[1] + 34)
            self._line(surface, shoulder, elbow, 8)
            self._line(surface, elbow, hand, 7)
            self._line(surface, hip, knee, 10)
            self._line(surface, knee, foot, 9)

    def _draw_lying(self, surface, hip, sleeping=False):
        shoulder = (hip[0] - 70, hip[1] - 2)
        head = (shoulder[0] - 24, shoulder[1] - 1)
        self._line(surface, hip, shoulder, 12)
        self._head(surface, head)
        for offset in (-12, 12):
            knee = (hip[0] + 72, hip[1] + offset)
            foot = (hip[0] + 135, hip[1] + offset)
            self._line(surface, hip, knee, 10)
            self._line(surface, knee, foot, 9)
        arm_a, arm_b = (hip[0] - 34, hip[1] + 4), (hip[0] - 12, hip[1] + 26)
        self._line(surface, shoulder, arm_a, 8)
        self._line(surface, arm_a, arm_b, 7)
        arm_c, arm_d = (hip[0] - 28, hip[1] - 25), (hip[0] + 4, hip[1] - 28)
        self._line(surface, shoulder, arm_c, 8)
        self._line(surface, arm_c, arm_d, 7)
        if sleeping:
            pygame.draw.arc(surface, BLACK, (head[0] - 3, head[1] - 22, 38, 28), 0.2, 2.5, 2)

    def _draw_sitting(self, surface, hip):
        # Blend from the horizontal pose to a seated pose around the fixed hip.
        t = smoothstep(self.pose_time / 1.35)
        lying_shoulder = (hip[0] - 70, hip[1] - 2)
        shoulder = (lerp(lying_shoulder[0], hip[0], t), lerp(lying_shoulder[1], hip[1] - 74, t))
        lying_head = (hip[0] - 94, hip[1] - 3)
        head = (lerp(lying_head[0], hip[0] - 12, t), lerp(lying_head[1], hip[1] - 96, t))
        self._line(surface, hip, shoulder, 12)
        self._head(surface, head)
        for dy in (-10, 10):
            lying_knee = (hip[0] + 72, hip[1] + dy)
            knee = (lerp(lying_knee[0], hip[0] - 65, t), hip[1] + dy)
            lying_foot = (hip[0] + 135, hip[1] + dy)
            foot = (lerp(lying_foot[0], hip[0] - 128, t), hip[1] + dy)
            self._line(surface, hip, knee, 10)
            self._line(surface, knee, foot, 9)
        support_elbow = (lerp(hip[0] - 34, hip[0] + 28, t), lerp(hip[1] + 4, hip[1] - 1, t))
        support_hand = (lerp(hip[0] - 12, hip[0] + 42, t), lerp(hip[1] + 26, hip[1] + 20, t))
        self._line(surface, shoulder, support_elbow, 8)
        self._line(surface, support_elbow, support_hand, 7)
        phase = math.sin(self.scratch_phase) * 5
        scratch_elbow = (shoulder[0] + 30, shoulder[1] - 20)
        scratch_hand = (head[0] + 8 + phase, head[1] - 17 + abs(phase) * 0.3)
        self._line(surface, shoulder, scratch_elbow, 8)
        self._line(surface, scratch_elbow, scratch_hand, 7)

    def _draw_guard(self, surface, hip, celebrate=False):
        shoulder = (hip[0], hip[1] - 74)
        head = (shoulder[0] - 12, shoulder[1] - 22)
        self._line(surface, hip, shoulder, 12)
        self._head(surface, head)
        for dy in (-10, 10):
            knee = (hip[0] - 65, hip[1] + dy)
            foot = (hip[0] - 128, hip[1] + dy)
            self._line(surface, hip, knee, 10)
            self._line(surface, knee, foot, 9)
        if celebrate:
            for side in (-1, 1):
                elbow = (shoulder[0] + side * 30, shoulder[1] - 30)
                hand = (elbow[0] + side * 18, elbow[1] - 26)
                self._line(surface, shoulder, elbow, 8)
                self._line(surface, elbow, hand, 7)
        else:
            elbow = (shoulder[0] + 27, shoulder[1] + 18)
            hand = (elbow[0] + 24, elbow[1] - 8)
            self._line(surface, shoulder, elbow, 8)
            self._line(surface, elbow, hand, 7)
            support = (shoulder[0] - 24, shoulder[1] + 28)
            self._line(surface, shoulder, support, 8)
            self._line(surface, support, (hip[0] - 4, hip[1] - 5), 7)
