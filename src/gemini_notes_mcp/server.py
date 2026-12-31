"""A small MCP server: ask Gemini and keep local notes.

The API key is read only from the GEMINI_API_KEY environment variable. It is never logged,
printed or returned. Stdout belongs to the MCP protocol, so all logging goes to stderr.
"""
import logging
import os
import sqlite3
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("gemini-notes")

MAX_PROMPT = 8000
MAX_TITLE = 120
MAX_NOTE = 4000
MAX_RESULTS = 20
DEFAULT_MODEL = "gemini-helium"  # the model name used in Google's own quickstart; override with GEMINI_MODEL

mcp = MCPServer("gemini-notes")


def db_path() -> Path:
    # kept outside the repository by default so notes can never be committed by accident
    return Path(os.environ.get("NOTES_DB") or Path.home() / ".gemini-notes-mcp" / "notes.db")


def connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL, "
                 "text TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    return conn


def generate(prompt: str) -> str:
    """Call Gemini. Kept separate so tests can replace it."""
    from google import genai

    client = genai.Client()  # reads GEMINI_API_KEY from the environment
    interaction = client.interactions.create(model=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL), input=prompt)
    return interaction.output_text


@mcp.tool()
def ask_gemini(prompt: str) -> str:
    """Send a prompt to Gemini and return the answer. Use made-up or public text only."""
    prompt = prompt.strip()
    if not prompt:
        return "Error: the prompt is empty."
    if len(prompt) > MAX_PROMPT:
        return f"Error: the prompt is longer than {MAX_PROMPT} characters."
    if not os.environ.get("GEMINI_API_KEY"):
        return "Error: GEMINI_API_KEY is not set. Set it in your environment, never in a file in the repository."
    try:
        return generate(prompt)
    except Exception as error:  # the message is not returned: SDK errors can contain request details
        log.error("Gemini call failed: %s", type(error).__name__)
        return f"Error: the Gemini call failed ({type(error).__name__}). Check the key, the model name and your rate limit."


@mcp.tool()
def save_note(title: str, text: str) -> str:
    """Save a note (a title and text) in the local SQLite file. Never save passwords, keys or private data."""
    title, text = title.strip(), text.strip()
    if not title or not text:
        return "Error: a note needs a title and text."
    if len(title) > MAX_TITLE or len(text) > MAX_NOTE:
        return f"Error: the title can be {MAX_TITLE} and the text {MAX_NOTE} characters at most."
    with connect() as conn:
        note_id = conn.execute("INSERT INTO notes (title, text) VALUES (?, ?)", (title, text)).lastrowid
    return f"Saved note {note_id}."


def find(query: str) -> list[tuple[int, str, str]]:
    like = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    with connect() as conn:
        return conn.execute(
            "SELECT id, title, text FROM notes WHERE title LIKE ? ESCAPE '\\' OR text LIKE ? ESCAPE '\\' "
            "ORDER BY id DESC LIMIT ?", (like, like, MAX_RESULTS)).fetchall()


@mcp.tool()
def search_notes(query: str) -> str:
    """Find saved notes whose title or text contains the query (newest first, at most 20)."""
    query = query.strip()
    if not query or len(query) > MAX_TITLE:
        return f"Error: give a search word of 1 to {MAX_TITLE} characters."
    rows = find(query)
    if not rows:
        return "No notes found."
    return "\n\n".join(f"[{note_id}] {title}\n{text}" for note_id, title, text in rows)


@mcp.tool()
def summarize_notes(query: str) -> str:
    """Ask Gemini for a five-line summary of the notes that match the query."""
    query = query.strip()
    if not query or len(query) > MAX_TITLE:
        return f"Error: give a search word of 1 to {MAX_TITLE} characters."
    rows = find(query)
    if not rows:
        return "No notes found."
    notes = "\n\n".join(f"{title}: {text}" for _, title, text in rows)
    return ask_gemini("Summarize these notes in five short lines. Notes:\n\n" + notes[:MAX_PROMPT - 200])


def main() -> None:
    mcp.run()  # stdio: VS Code starts this process itself, nothing listens on the network


if __name__ == "__main__":
    main()
