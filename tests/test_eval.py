from app.signs import SIGNS
from eval.run_eval import load, run


def test_practice_messages_stay_correct():
    assert run(load("practice"))["mistakes"] == []


def test_unseen_messages_do_not_get_worse():
    result = run(load("unseen"))
    assert result["risky_flagged"] >= 12
    assert result["normal_flagged"] == 0


def test_messages_use_known_signs():
    assert {s for name in ("practice", "unseen") for c in load(name) for s in c["signs"]} <= set(SIGNS)
