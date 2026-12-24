from flask import Flask, request
from planner import make_plan, chapters     # planning logic

app = Flask(__name__)

@app.route("/")
def home():
    days = request.args.get("days", 3, type=int)   # default is 3
    days = max(1, min(days, 60))                    # keep between 1 and 60

    page = f"""
    <h1>AI Study Planner</h1>
    <form>
        Days left:
        <input name="days" type="number" min="1" max="60" value="{days}">
        <button>Make plan</button>
    </form>
    """
    for number, today in enumerate(make_plan(chapters, days), start=1):
        page += f"<h3>Day {number}</h3><ul>"
        for c in today:
            page += f"<li>{c['name']}</li>"
        if not today:
            page += "<li>Revision</li>"
        page += "</ul>"
    return page

if __name__ == "__main__":
    app.run(debug=True)