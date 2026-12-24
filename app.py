from flask import Flask, request, redirect
from markupsafe import escape
from planner import make_plan
import sqlite3

app = Flask(__name__)

def run(query, values=()):
    con = sqlite3.connect("planner.db")
    rows = con.execute(query, values).fetchall()
    con.commit()
    con.close()
    return rows

run("CREATE TABLE IF NOT EXISTS chapters (name TEXT, important INTEGER, done INTEGER)")

@app.route("/")
def home():
    days = request.args.get("days", 3, type=int)    # default is 3
    days = max(1, min(days, 60))                    # keep between 1 and 60

    chapters = []
    query = "SELECT rowid, name, important, done FROM chapters"
    for id, name, important, done in run(query):
        chapters.append({"id": id, "name": name, "important": important, "done": done})

    page = f"""
    <h1>AI Study Planner</h1>
    <form action="/add" method="post">
        <input name="name" placeholder="Chapter name" required>
        <label><input type="checkbox" name="important"> Important</label>
        <button>Add chapter</button>
    </form>
    <form>
        Days left:
        <input name="days" type="number" min="1" max="60" value="{days}">
        <button>Make plan</button>
    </form>
    """
    for number, today in enumerate(make_plan(chapters, days), start=1):
        page += f"<h3>Day {number}</h3><ul>"
        for c in today:
            page += f"""
            <li>
                <form action="/done/{c['id']}" method="post">
                    {escape(c['name'])} <button>Done</button>
                </form>
            </li>
            """
        if not today:
            page += "<li>Revision</li>"
        page += "</ul>"
    return page

@app.route("/add", methods=["POST"])
def add():
    important = 1 if "important" in request.form else 0
    run("INSERT INTO chapters VALUES (?, ?, 0)", (request.form["name"], important))
    return redirect("/")

@app.route("/done/<int:id>", methods=["POST"])
def done(id):
    run("UPDATE chapters SET done = 1 WHERE rowid = ?", (id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)