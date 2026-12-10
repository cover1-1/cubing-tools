# csTimer-style scramble drawings

`scramble_drawer.py` applies a cube scramble to a real sticker state and draws
the resulting U/L/F/R/B/D net. It supports 2x2 through 7x7, wide moves, inner
slices, and the cube-based WCA event aliases (3BLD, OH, FMC, 4BLD, and 5BLD).

```python
from relay_scrambler import draw_cube_scramble, draw_scramble

image = draw_cube_scramble("R U R' U'", size=3)
image.save("scramble.png")

# Equivalent event-based API:
image = draw_scramble("4x4", "Rw U 2Rw' F2")
```

The relay web app automatically displays these nets below generated cube-event
scrambles. The remaining WCA puzzles require their own state models; the app
continues to show their valid text scrambles without an inaccurate cube net.
