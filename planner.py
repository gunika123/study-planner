import math

chapters = [
    {"name": "Trees",  "important": True,  "done": False},
    {"name": "Arrays", "important": False, "done": True},
    {"name": "Graphs", "important": False, "done": False},
    {"name": "DP",     "important": True,  "done": False},
    {"name": "Heaps",  "important": True,  "done": False},
]

ordered = []
for c in chapters:
    if c["important"] and not c["done"]:
        ordered.append(c)
for c in chapters:
    if not c["important"] and not c["done"]:
        ordered.append(c)
days = 10
per_day = math.ceil(len(ordered) / days)
start = 0
for day in range(days):
    remaining = len(ordered) - start
    count = math.ceil(remaining / (days - day))
    today = ordered[start:start + count]
    start += count

    print(f"DAY {day + 1}:")
    if today:
        for c in today:
            print("  -", c["name"])
    else:
        print("  - Revision / practice")