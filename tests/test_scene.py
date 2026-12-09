import unittest
from game.scene import Scene, Stage


class SceneTests(unittest.TestCase):
    def test_scene_starts_with_fall(self):
        scene = Scene()
        self.assertEqual(scene.stage, Stage.FALLING)

    def test_restart_resets_timeline(self):
        scene = Scene()
        scene.timer = 42
        scene.transition(Stage.GUARD)
        scene.reset()
        self.assertEqual(scene.stage, Stage.FALLING)
        self.assertEqual(scene.timer, 0)


if __name__ == "__main__":
    unittest.main()
