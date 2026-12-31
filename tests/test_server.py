import pytest

from gemini_notes_mcp import server


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("NOTES_DB", str(tmp_path / "notes.db"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def test_notes_round_trip():
    assert server.save_note("Prompt tip", "Say context, task and format.") == "Saved note 1."
    assert "Say context" in server.search_notes("context")
    assert server.search_notes("nothing here") == "No notes found."


def test_search_treats_wildcards_as_text():
    server.save_note("Plain", "no percent sign")
    assert server.search_notes("%") == "No notes found."
    assert server.search_notes("_") == "No notes found."


def test_input_limits():
    assert server.save_note("", "x").startswith("Error")
    assert server.save_note("t", "x" * (server.MAX_NOTE + 1)).startswith("Error")
    assert server.ask_gemini("x" * (server.MAX_PROMPT + 1)).startswith("Error")


def test_missing_key_is_reported_without_calling_gemini(monkeypatch):
    monkeypatch.setattr(server, "generate", lambda prompt: pytest.fail("must not be called"))
    assert "GEMINI_API_KEY is not set" in server.ask_gemini("hello")


def test_key_never_appears_in_errors(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "AIza-secret-test-value")

    def boom(prompt):
        raise RuntimeError("request failed with key AIza-secret-test-value")

    monkeypatch.setattr(server, "generate", boom)
    answer = server.ask_gemini("hello")
    assert answer.startswith("Error")
    assert "AIza-secret-test-value" not in answer


def test_summarize_uses_matching_notes(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    seen = {}
    monkeypatch.setattr(server, "generate", lambda prompt: seen.setdefault("p", prompt) and "summary")
    server.save_note("Memory", "Use a notes file.")
    assert server.summarize_notes("notes") == "summary"
    assert "Use a notes file." in seen["p"]
