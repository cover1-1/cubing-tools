# Cubing tools

A small collection of cubing tools, grouped by subproject.

```
relay_scrambler/  Web app, terminal relay generator, and scramble CLI.
results_analysis/ Result-number parsing utility and its source data.
b_set_trainer/    B-set image and interactive algorithm trainer.
wca_visualizer/   Reusable Pillow module for visual WCA scramble sheets.
```

## Run the relay web app

```powershell
cd relay_scrambler
python -m pip install -r requirements.txt
python app.py
```

Then visit `http://127.0.0.1:5000`.

## Other entry points

```powershell
cd relay_scrambler
python scramblers.py 3x3 -n 5  # generate five 3x3 scrambles
python cli.py               # terminal relay generator

cd ../results_analysis
python results_ranking.py

cd ../b_set_trainer
python trainer.py
```

## Visual WCA scramble sheet

```powershell
python -m pip install -r relay_scrambler/requirements.txt
python -m wca_visualizer --output wca_scrambles.png
```

See [wca_visualizer/README.md](wca_visualizer/README.md) for the reusable Python API.

The relay app also includes csTimer-style state drawings for its cube events;
see [relay_scrambler/DRAWING.md](relay_scrambler/DRAWING.md).
