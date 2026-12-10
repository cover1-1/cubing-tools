# WCA scramble visualizer

Creates a Pillow image sheet with a colored puzzle diagram and generated scramble for each current WCA event.

From the repository root:

```powershell
python -m pip install -r relay_scrambler/requirements.txt
python -m wca_visualizer --output wca_scrambles.png
```

Use `--no-show` when you only want to save the PNG. `--multi-blind-cubes 5` puts five 3x3 scrambles on the Multi-Blind card.

## Use from another Python program

```python
from wca_visualizer import generate_wca_scrambles, render_event_card, render_wca_overview

scrambles = generate_wca_scrambles()
card = render_event_card("3x3", scrambles["3x3"])
card.save("my_3x3_scramble.png")

sheet = render_wca_overview(scrambles)
sheet.save("all_events.png")
```

`render_wca_overview` also accepts your own mapping, so it can display scrambles produced by another program.
