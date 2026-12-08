from flask import Flask, request, render_template
from monuments import load_monuments, get_image

app = Flask(__name__)

@app.route("/")
def home():
    monuments = load_monuments()
    states = sorted({m["state"] for m in monuments})
    chosen = request.args.get("state", "")
    if chosen:
        monuments = [m for m in monuments if m["state"] == chosen]
    for m in monuments:
        m["image"] = get_image(m["name"])
    return render_template("index.html", monuments=monuments, states=states, chosen=chosen)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=7001)
