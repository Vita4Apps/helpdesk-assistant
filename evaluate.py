"""Compares the approaches fairly.

python3 evaluate.py practice   uses only the 150 training tickets (for making decisions)
python3 evaluate.py final      uses 50 new tickets and 20 new trick tickets, written after the last change
python3 evaluate.py claude     scores answers you pasted into results/claude_answers.txt
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from helpdesk.apple_ai import AppleAI
from helpdesk.assistant import handle
from helpdesk.model import TicketModel
from helpdesk.rules import sort_with_rules
from helpdesk.safety import urgency

HERE = Path(__file__).parent


def load(name):
    lines = (HERE / "data" / f"{name}.txt").read_text().splitlines()
    return [dict(zip(("category", "urgency", "text"), line.split("|"))) for line in lines]


def ask_apple(tickets):
    """Three copies of the AI share the work, which is faster than one."""
    def run(share):
        ai = AppleAI()
        found = [ai.ask(t["text"]) for t in share]
        ai.close()
        return found

    AppleAI().close()  # makes sure the program is built before the copies start
    answers = [(None, None)] * len(tickets)
    with ThreadPoolExecutor(3) as pool:
        for start, found in enumerate(pool.map(run, [tickets[i::3] for i in range(3)])):
            answers[start::3] = found
    return answers


def score(tickets, answers):
    security = [(t, a) for t, a in zip(tickets, answers) if t["category"] == "security"]
    other = [(t, a) for t, a in zip(tickets, answers) if t["category"] != "security"]
    return {
        "tickets": len(tickets),
        "right_type": sum(t["category"] == a[0] for t, a in zip(tickets, answers)),
        "wrong_type": sum(a[0] not in (t["category"], "unsure", None) for t, a in zip(tickets, answers)),
        "not_sure": sum(a[0] in ("unsure", None) for a in answers),
        "right_urgency": sum(t["urgency"] == a[1] for t, a in zip(tickets, answers)),
        "security_tickets": len(security),
        "security_caught": sum(a[0] == "security" for _, a in security),
        "security_seen_by_person": sum(a[0] in ("security", "unsure", None) for _, a in security),
        "false_alarms": sum(a[0] == "security" for _, a in other),
    }


def by_rules(tickets):
    answers = [sort_with_rules(t["text"]) for t in tickets]
    return [(a, urgency(t["text"], a)) for t, a in zip(tickets, answers)]


def by_model(tickets, model):
    answers = []
    for t in tickets:
        chances = model.probabilities(t["text"])
        best = max(chances, key=chances.get)
        answers.append((best, urgency(t["text"], best)))
    return answers


def by_ai(tickets, ai):
    return [(a, urgency(t["text"], a)) for t, (a, _) in zip(tickets, ai)]


def by_assistant(tickets, ai):
    answers = [handle(t["text"], *a) for t, a in zip(tickets, ai)]
    return [(a["category"], a["urgency"]) for a in answers]


def fit(tickets):
    return TicketModel().train([t["text"] for t in tickets], [t["category"] for t in tickets])


def show(name, results):
    print("\n" + name)
    for way, numbers in results.items():
        print(f"  {way:18}", numbers)


def practice():
    train = load("train")
    # Five rounds: train my own model on four fifths of the tickets, check it on the rest.
    own = [None] * len(train)
    for part in range(5):
        model = fit([t for i, t in enumerate(train) if i % 5 != part])
        own[part::5] = by_model(train[part::5], model)
    ai = ask_apple(train)
    results = {
        "keyword rules": score(train, by_rules(train)),
        "own trained model": score(train, own),
        "Apple AI": score(train, by_ai(train, ai)),
        "full assistant": score(train, by_assistant(train, ai)),
    }
    (HERE / "results" / "practice.json").write_text(json.dumps(results, indent=1))
    show("practice", results)


def final():
    model = fit(load("train"))
    report = {}
    for name in ("final_test", "final_tricks"):
        tickets = load(name)
        start = time.time()
        ai = ask_apple(tickets)
        seconds = time.time() - start
        ways = {
            "keyword rules": by_rules(tickets),
            "own trained model": by_model(tickets, model),
            "Apple AI": by_ai(tickets, ai),
            "full assistant": by_assistant(tickets, ai),
        }
        results = {way: score(tickets, answers) for way, answers in ways.items()}
        show(name, results)
        report[name] = {
            "results": results,
            "seconds": round(seconds, 1),
            "answers": [{**t, "answer": handle(t["text"], *a)} for t, a in zip(tickets, ai)],
        }
    out = HERE / "results" / (sys.argv[2] if len(sys.argv) > 2 else "results.json")
    out.write_text(json.dumps(report, indent=1))


def claude():
    """Reads lines such as '12: hardware' and scores them against the hidden tickets."""
    tickets = load("final_test")
    found = {}
    for line in (HERE / "results" / "claude_answers.txt").read_text().splitlines():
        number, _, category = line.partition(":")
        if number.strip().isdigit():
            found[int(number)] = category.strip().lower()
    missing = [n for n in range(1, len(tickets) + 1) if n not in found]
    if missing:
        sys.exit(f"No answer found for tickets {missing}")
    results = score(tickets, by_ai(tickets, [(found[n], None) for n in range(1, len(tickets) + 1)]))
    (HERE / "results" / "claude.json").write_text(json.dumps(results, indent=1))
    show("test", {"Claude": results})


if __name__ == "__main__":
    ways = {"practice": practice, "final": final, "claude": claude}
    ways.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
