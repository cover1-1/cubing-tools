# Cubing tools

A small collection of cubing tools, grouped by subproject.

```
relay_scrambler/  Web app, terminal relay generator, and scramble CLI.
results_analysis/ Result-number parsing utility and its source data.
b_set_trainer/    B-set image and interactive algorithm trainer.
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
