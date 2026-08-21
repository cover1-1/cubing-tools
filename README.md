# Cubing tools

A small collection of cubing experiments: a relay-scramble web app, a terminal relay generator, a scramble CLI, and a couple of standalone utilities.

## Run the relay web app

```powershell
python -m pip install -r requirements.txt
python relayApp.py
```

Then visit `http://127.0.0.1:5000`.

## Other entry points

```powershell
python m.py 3x3 -n 5       # generate five 3x3 scrambles
python relay.py            # terminal relay generator
python resultsranking.py   # analyze decimal results in data.txt
python trainer.py          # B-set trainer image and algorithms
```

`interview.py` is a standalone web-scraping exercise and is not part of the relay app.
