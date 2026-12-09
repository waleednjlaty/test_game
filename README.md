# Interactive 2D Stickman

A procedural 2D animation playground built with Python, Pygame, OpenCV and MediaPipe. It features a Xiao-Xiao-inspired monochrome stick figure, a timed AKM-inspired prop-impact sequence, skeletal poses, a ball interaction with a visible shot tracer, optional webcam hand tracking, face detection, and stylized screen effects.

## Requirements

- Python 3.12 recommended
- A webcam for hand/face interaction (the scene still runs without one)

## Setup

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run this in the same terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Controls

- **R**: restart the scene
- **C**: toggle webcam preview
- **ESC**: quit
- Move your **index fingertip** in view of the webcam to move the in-game pointer.
- Pinch thumb and index finger to interact.
- Face detection can trigger the finale once the guard/ball sequence has completed. If no webcam is available, press **F** to trigger the finale manually.

## Scene sequence

1. Stick figure falls into the framed play area, collapses and becomes completely still.
2. After a three-second pause, a stylized wooden/metal prop falls, bounces off the head, and settles flat.
3. The figure sits up around a fixed hip pivot, extends both legs, and scratches its head.
4. The figure enters guard mode. A ball appears and the character performs a stylized shot/impact interaction.
5. The webcam hand tracker controls a pointer. Face detection (or **F**) starts the screen-crack/explosion finale.
6. The character is stunned, exits the frame and lies down to sleep.

## Project structure

```text
game/
  app.py          Pygame application loop and input
  scene.py        Timed scene state machine
  character.py    Procedural skeletal character and poses
  physics.py      Small deterministic 2D physics helpers
  props.py        Stylized prop and ball
  camera.py       OpenCV camera + MediaPipe hand tracking
  effects.py      Particles, screen crack and impact effects
  audio.py        Optional procedural sound effects
  settings.py     Display and scene configuration
  geometry.py     Vector and interpolation helpers
tests/
  test_physics.py
  test_scene.py
main.py
```

## Notes

- The camera is optional. If OpenCV or MediaPipe cannot initialize, the animation remains playable with keyboard fallback.
- The prop is a simplified fictional game object, not a functional weapon model.
- The game uses procedural drawings; no external image or sound assets are required.
- The first launch may take a little longer while MediaPipe initializes.
