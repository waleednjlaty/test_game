import unittest
from game.scene import Scene, Stage


class SceneTests(unittest.TestCase):
    def test_scene_starts_with_fall(self):
        scene = Scene()
        self.assertEqual(scene.stage, Stage.FALLING)

    def test_lying_wait_is_exactly_three_seconds(self):
        scene = Scene()
        scene.transition(Stage.LYING_WAIT)
        scene.timer = 2.99
        scene.update(0.005)
        self.assertIsNone(scene.prop)
        scene.update(0.01)
        self.assertIsNotNone(scene.prop)
        self.assertEqual(scene.stage, Stage.PROP_DROP)

    def test_restart_resets_timeline(self):
        scene = Scene()
        scene.timer = 42
        scene.transition(Stage.GUARD)
        scene.reset()
        self.assertEqual(scene.stage, Stage.FALLING)
        self.assertEqual(scene.timer, 0)


if __name__ == "__main__":
    unittest.main()
