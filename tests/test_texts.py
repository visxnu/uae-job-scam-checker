"""Every language must explain every sign, or the page would break."""
import json
from pathlib import Path

import pytest

from app.signs import SIGNS

TEXTS = Path(__file__).parent.parent / "web" / "src" / "text"


def load(language):
    return json.loads((TEXTS / f"{language}.json").read_text(encoding="utf-8"))


def shape(value):
    if isinstance(value, dict):
        return {key: shape(item) for key, item in value.items()}
    return len(value) if isinstance(value, list) else None


@pytest.mark.parametrize("language", ["en", "hi", "ml"])
def test_language_is_complete(language):
    assert set(load(language)["signs"]) == set(SIGNS)
    assert shape(load(language)) == shape(load("en"))
