from flask import Flask, render_template, request, jsonify
from m import (
    scramble_2x2, scramble_3x3, scramble_4x4, scramble_5x5,
    scramble_6x6, scramble_7x7, scramble_pyraminx, scramble_clock,
    scramble_skewb, scramble_megaminx, scramble_sq1,
)

app = Flask(__name__)

EVENTS = {
    "2x2": scramble_2x2, "3x3": scramble_3x3, "4x4": scramble_4x4,
    "5x5": scramble_5x5, "6x6": scramble_6x6, "7x7": scramble_7x7,
    "Pyraminx": scramble_pyraminx, "Clock": scramble_clock,
    "Skewb": scramble_skewb, "Megaminx": scramble_megaminx,
    "3x3 OH": scramble_3x3, "Square-1": scramble_sq1,
}

@app.route("/")
def index():
    return render_template("index.html", events=list(EVENTS.keys()))

@app.route("/scramble", methods=["POST"])
def scramble():
    selected = request.json.get("events", [])
    results = {event: EVENTS[event]() for event in selected if event in EVENTS}
    return jsonify(results)

if __name__ == "__main__":
    app.run(debug=True)