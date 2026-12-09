import pygame
from .settings import WIDTH, HEIGHT, FPS, TITLE
from .scene import Scene
from .camera import CameraTracker
from .audio import Audio


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    scene = Scene()
    tracker = CameraTracker()
    audio = Audio()
    running = True
    force_finale = False
    last_stage = scene.stage

    try:
        while running:
            dt = min(clock.tick(FPS) / 1000.0, 0.04)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        scene.reset()
                        force_finale = False
                    elif event.key == pygame.K_c:
                        tracker.show_preview = not tracker.show_preview
                    elif event.key == pygame.K_f:
                        force_finale = True

            tracker.update()
            scene.update(dt, tracker, force_finale)
            if scene.stage != last_stage:
                if scene.stage.name in ("PROP_DROP", "PROP_BOUNCE", "STUNNED"):
                    audio.tone(140 if scene.stage.name != "STUNNED" else 520, 0.16)
                last_stage = scene.stage
            scene.draw(screen, tracker)
            pygame.display.flip()
    finally:
        tracker.close()
        audio.close()
        pygame.quit()


if __name__ == "__main__":
    main()
