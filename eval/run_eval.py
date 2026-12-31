"""Measure the rules on made-up messages: python -m eval.run_eval

practice_messages.json was used to improve the rules, so its score is flattering.
unseen_messages.json was written afterwards and the rules were never changed to
fit it, so its score is the honest one. Keep it that way.
"""
import json
from pathlib import Path

from app.signs import find_signs


def run(cases):
    caught = false_alarms = expected = found = correct = 0
    mistakes = []
    for case in cases:
        want, got = set(case["signs"]), {s["id"] for s in find_signs(case["message"])}
        caught += bool(want and got)
        false_alarms += bool(got and not want)
        expected, found, correct = expected + len(want), found + len(got), correct + len(want & got)
        if want != got:
            mistakes.append((case["id"], sorted(want - got), sorted(got - want)))
    risky = sum(bool(c["signs"]) for c in cases)
    return {
        "risky_messages": risky, "risky_flagged": caught,
        "normal_messages": len(cases) - risky, "normal_flagged": false_alarms,
        "signs_expected": expected, "signs_found": found, "signs_correct": correct,
        "mistakes": mistakes,
    }


def load(name):
    return json.loads((Path(__file__).parent / f"{name}_messages.json").read_text(encoding="utf-8"))


def main():
    for name in ("practice", "unseen"):
        r = run(load(name))
        print(f"{name} messages")
        print(f"  Risky messages with a warning:  {r['risky_flagged']} of {r['risky_messages']}")
        print(f"  Normal messages with a warning: {r['normal_flagged']} of {r['normal_messages']}")
        print(f"  Signs found:     {r['signs_correct']} of {r['signs_expected']}")
        print(f"  Signs not meant: {r['signs_found'] - r['signs_correct']}")
        for case, missed, extra in r["mistakes"]:
            print(f"    {case}: missed {missed or 'nothing'}, extra {extra or 'nothing'}")


if __name__ == "__main__":
    main()
