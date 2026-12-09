from dataclasses import dataclass
from .geometry import clamp


@dataclass
class Body:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    angle: float = 0.0
    angular_velocity: float = 0.0
    radius: float = 12.0
    resting: bool = False


def integrate(body, dt, gravity=1500.0, air_drag=0.0):
    if body.resting:
        return
    body.vy += gravity * dt
    if air_drag:
        body.vx *= max(0.0, 1.0 - air_drag * dt)
    body.x += body.vx * dt
    body.y += body.vy * dt
    body.angle += body.angular_velocity * dt


def collide_floor(body, floor_y, restitution=0.0, friction=0.82):
    if body.y + body.radius >= floor_y:
        body.y = floor_y - body.radius
        if abs(body.vy) < 70:
            body.vy = 0.0
            body.vx *= friction
            body.angular_velocity *= friction
            if abs(body.vx) < 8 and abs(body.angular_velocity) < 0.08:
                body.vx = 0.0
                body.angular_velocity = 0.0
                body.resting = True
        else:
            body.vy = -abs(body.vy) * clamp(restitution, 0.0, 1.0)
    return body


def advance(body, dt, floor_y, gravity=1500.0, restitution=0.0):
    integrate(body, dt, gravity=gravity, air_drag=0.05)
    return collide_floor(body, floor_y, restitution=restitution)
