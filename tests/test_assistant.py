from types import SimpleNamespace

import anthropic
import pytest

from assistant.answer import NOT_FOUND, Answer, Assistant, ask_claude, redact
from assistant.evaluate import evaluate, load
from assistant.search import Search, load_sections


def test_every_section_is_loaded():
    sections = load_sections()
    assert len({s.source for s in sections}) == len(sections)
    assert all(s.text for s in sections)


def test_answer_has_a_source():
    a = Assistant().ask("Does the company pay for my wifi?")
    assert "₹1,000" in a.answer
    assert a.source.endswith("Internet allowance")


def test_unknown_topic_is_refused():
    assert Assistant().ask("Is there a gym membership benefit?") == NOT_FOUND


def test_personal_data_is_removed():
    text = redact("I am at asha@example.com, 98100 12345, PAN ABCDE1234F, 1234 5678 9012")
    assert text == "I am at <EMAIL>, <PHONE>, PAN <PAN>, <AADHAAR>"


def test_model_never_sees_personal_data():
    seen = []
    Assistant(write=lambda q, hits: seen.append(q) or NOT_FOUND).ask(
        "My number is 9810012345, what is my notice period?"
    )
    assert "9810012345" not in seen[0]


def test_quality_does_not_fall():
    r = evaluate(load("data/policy_eval.csv"))
    assert r["correct answer"] >= 0.95
    assert r["correct refusal"] >= 0.8


@pytest.fixture
def fake_claude(monkeypatch):
    """Replace the network call, so that the tests need no key and cost nothing."""
    reply = SimpleNamespace(stop_reason="end_turn", parsed_output=None)
    client = SimpleNamespace(messages=SimpleNamespace(parse=lambda **kw: reply))
    monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
    return reply


def test_claude_answer_needs_a_real_source(fake_claude):
    hits = Search(load_sections()).find("What is my notice period?")
    good = Answer(found=True, answer="60 days.", source=hits[0].section.source)
    fake_claude.parsed_output = good
    assert ask_claude("What is my notice period?", hits) == good
    fake_claude.parsed_output = good.model_copy(update={"source": "Invented Policy"})
    assert ask_claude("What is my notice period?", hits) == NOT_FOUND


def test_claude_refusal_is_an_error(fake_claude):
    fake_claude.stop_reason = "refusal"
    with pytest.raises(RuntimeError):
        ask_claude("x", Search(load_sections()).find("x"))
