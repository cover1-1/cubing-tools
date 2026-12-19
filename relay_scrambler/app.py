from io import BytesIO

from flask import Flask, jsonify, render_template, request, send_file

try:  # Supports both `python app.py` and `from relay_scrambler import app`.
    from .scramble_drawer import draw_scramble
    from .scramblers import PUZZLES
except ImportError:
    from scramble_drawer import draw_scramble
    from scramblers import PUZZLES

app = Flask(__name__)

EVENTS = {
    "2x2": PUZZLES["2x2"], "3x3": PUZZLES["3x3"], "4x4": PUZZLES["4x4"],
    "5x5": PUZZLES["5x5"], "6x6": PUZZLES["6x6"], "7x7": PUZZLES["7x7"],
    "Pyraminx": PUZZLES["pyraminx"], "Clock": PUZZLES["clock"],
    "Skewb": PUZZLES["skewb"], "Megaminx": PUZZLES["megaminx"],
    "3x3 OH": PUZZLES["3x3"], "Square-1": PUZZLES["sq1"],
}

# Event-label to state renderer key for every event the app can generate.
DRAWABLE_EVENTS = {
    "2x2": "2x2", "3x3": "3x3", "4x4": "4x4", "5x5": "5x5",
    "6x6": "6x6", "7x7": "7x7", "3x3 OH": "3oh",
    "Pyraminx": "pyraminx", "Clock": "clock", "Skewb": "skewb",
    "Megaminx": "megaminx", "Square-1": "square1",
}

@app.route("/")
def index():
    return render_template("index.html", events=list(EVENTS.keys()))

@app.route("/scramble", methods=["POST"])
def scramble():
    payload = request.get_json(silent=True) or {}
    selected = payload.get("events", [])
    if not isinstance(selected, list):
        return jsonify(error="'events' must be a list."), 400

    results = {event: EVENTS[event]() for event in selected if event in EVENTS}
    return jsonify(results)


@app.route("/draw-scramble", methods=["POST"])
def draw_scramble_route():
    """Return a csTimer-style state drawing for one generated relay scramble."""
    payload = request.get_json(silent=True) or {}
    event = payload.get("event")
    scramble = payload.get("scramble")
    if not isinstance(event, str) or not isinstance(scramble, str):
        return jsonify(error="'event' and 'scramble' must be strings."), 400
    if event not in DRAWABLE_EVENTS:
        return jsonify(error=f"No state renderer is available for {event}."), 422

    try:
        image = draw_scramble(DRAWABLE_EVENTS[event], scramble, sticker_size=26)
    except ValueError as error:
        return jsonify(error=str(error)), 422
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")

if __name__ == "__main__":
    app.run(debug=True)
