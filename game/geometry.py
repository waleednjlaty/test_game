import math


def lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def distance(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def clamp(value, low, high):
    return max(low, min(high, value))
