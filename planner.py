import math

chapters = [
    {"name": "Trees",  "important": True,  "done": False},
    {"name": "Arrays", "important": False, "done": True},
    {"name": "Graphs", "important": False, "done": False},
    {"name": "DP",     "important": True,  "done": False},
    {"name": "Heaps",  "important": True,  "done": False},
]

def make_plan(chapters, days):
    ordered = []
    for c in chapters:
        if c["important"] and not c["done"]:
            ordered.append(c)
    for c in chapters:
        if not c["important"] and not c["done"]:
            ordered.append(c)

    plan = []
    start = 0
    for day in range(days):
        count = math.ceil((len(ordered) - start) / (days - day))
        plan.append(ordered[start:start + count])
        start += count
    return plan

if __name__ == "__main__":
    for day, today in enumerate(make_plan(chapters, 10), start=1):
        print(f"Day {day}:")
        for c in today:
            print("  -", c["name"])
        if not today:
            print("  - Revision / practice")