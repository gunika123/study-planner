from flask import Flask, request, redirect
from markupsafe import escape
from planner import make_plan
from datetime import date
import sqlite3

app = Flask(__name__)

def run(query, values=()):
    con = sqlite3.connect("planner.db")
    rows = con.execute(query, values).fetchall()
    con.commit()
    con.close()
    return rows

run("CREATE TABLE IF NOT EXISTS chapters (name TEXT, important INTEGER, done INTEGER)")
run("CREATE TABLE IF NOT EXISTS exam (day TEXT)")

STYLE = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Quicksand:wght@500;700&display=swap" rel="stylesheet">
<style>
    body { font-family: 'Quicksand', sans-serif; max-width: 520px; margin: 0 auto; padding: 24px; min-height: 100vh; color: #4a3f63; background: linear-gradient(160deg, #ffe4f1, #e6e9ff, #e0fbf1) fixed; }
    h1 { text-align: center; color: #7c5cbf; }
    .card { background: white; border-radius: 20px; padding: 14px 18px; margin: 12px 0; box-shadow: 0 6px 18px #7c5cbf22; }
    input[type=text], input[type=date] { font: inherit; padding: 8px 12px; border: 2px solid #e3d9fa; border-radius: 14px; }
    button { font: inherit; font-weight: 700; background: #a78bfa; color: white; border: none; border-radius: 20px; padding: 8px 16px; cursor: pointer; }
    button:hover { background: #f472b6; }
    .task { display: flex; justify-content: space-between; align-items: center; margin: 8px 0; }
    .bar { background: #eee8fc; border-radius: 10px; height: 14px; }
    .fill { background: linear-gradient(90deg, #f9a8d4, #a78bfa); height: 14px; border-radius: 10px; }
    .sticker { position: fixed; font-size: 42px; pointer-events: none; opacity: 0.7; }
</style>
<div class="sticker" style="top:20px; left:16px">🌸</div>
<div class="sticker" style="top:30px; right:16px">⭐</div>
<div class="sticker" style="bottom:20px; left:16px">🧸</div>
<div class="sticker" style="bottom:20px; right:16px">🍓</div>
"""

@app.route("/")
def home():
    chapters = []
    for id, name, important, done in run("SELECT rowid, name, important, done FROM chapters"):
        chapters.append({"id": id, "name": name, "important": important, "done": done})

    saved = run("SELECT day FROM exam")
    exam_day = saved[0][0] if saved else ""
    finished = sum(c["done"] for c in chapters)
    percent = finished * 100 / len(chapters) if chapters else 0

    page = STYLE + f"""
    <h1>📚 AI Study Planner ✨</h1>
    <div class="card">
        🎯 {finished} of {len(chapters)} chapters done
        <div class="bar"><div class="fill" style="width:{percent}%"></div></div>
    </div>
    <form class="card" action="/add" method="post">
        <input type="text" name="name" placeholder="Chapter name" required>
        <label><input type="checkbox" name="important"> 🔥 Important</label>
        <button>Add</button>
    </form>
    <form class="card" action="/exam" method="post">
        🗓️ Exam date:
        <input type="date" name="day" value="{escape(exam_day)}" required>
        <button>Save</button>
    </form>
    <form class="card" action="/reset" method="post" onsubmit="return confirm('Reset all progress?')">
        <button>🔄 Reset progress</button>
    </form>
    """
    if not exam_day:
        return page + "<div class='card'>Add your exam date to see the plan 🌷</div>"

    days = (date.fromisoformat(exam_day) - date.today()).days
    if days < 1:
        return page + "<div class='card'>Pick a future date 🐣</div>"

    for number, today in enumerate(make_plan(chapters, days), start=1):
        page += f"<div class='card'><h3>🌼 Day {number}</h3>"
        for c in today:
            star = "🔥" if c["important"] else "📖"
            page += f"""
            <form class="task" action="/done/{c['id']}" method="post">
                <span>{star} {escape(c['name'])}</span> <button>Done ✓</button>
            </form>
            """
        if not today:
            page += "<p>🔁 Revision time</p>"
        page += "</div>"
    return page

@app.route("/add", methods=["POST"])
def add():
    important = 1 if "important" in request.form else 0
    run("INSERT INTO chapters VALUES (?, ?, 0)", (request.form["name"], important))
    return redirect("/")

@app.route("/exam", methods=["POST"])
def exam():
    run("DELETE FROM exam")
    run("INSERT INTO exam VALUES (?)", (request.form["day"],))
    return redirect("/")

@app.route("/done/<int:id>", methods=["POST"])
def done(id):
    run("UPDATE chapters SET done = 1 WHERE rowid = ?", (id,))
    return redirect("/")

@app.route("/reset", methods=["POST"])
def reset():
    run("UPDATE chapters SET done = 0")
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)