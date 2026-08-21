from flask import Flask, render_template, request, jsonify
from scramblers import PUZZLES

app = Flask(__name__)

EVENTS = {
    "2x2": PUZZLES["2x2"], "3x3": PUZZLES["3x3"], "4x4": PUZZLES["4x4"],
    "5x5": PUZZLES["5x5"], "6x6": PUZZLES["6x6"], "7x7": PUZZLES["7x7"],
    "Pyraminx": PUZZLES["pyraminx"], "Clock": PUZZLES["clock"],
    "Skewb": PUZZLES["skewb"], "Megaminx": PUZZLES["megaminx"],
    "3x3 OH": PUZZLES["3x3"], "Square-1": PUZZLES["sq1"],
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

if __name__ == "__main__":
    app.run(debug=True)
