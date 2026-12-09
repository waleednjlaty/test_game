import unittest
from game.physics import Body, integrate, collide_floor


class PhysicsTests(unittest.TestCase):
    def test_gravity_increases_downward_velocity(self):
        body = Body(10, 10)
        integrate(body, 0.1, gravity=100)
        self.assertAlmostEqual(body.vy, 10)

    def test_floor_collision_stops_slow_body(self):
        body = Body(20, 95, vy=10, radius=10)
        collide_floor(body, 100, restitution=0)
        self.assertEqual(body.y, 90)
        self.assertEqual(body.vy, 0)

    def test_floor_collision_bounces_fast_body(self):
        body = Body(20, 95, vy=200, radius=10)
        collide_floor(body, 100, restitution=0.5)
        self.assertEqual(body.y, 90)
        self.assertEqual(body.vy, -100)


if __name__ == "__main__":
    unittest.main()
