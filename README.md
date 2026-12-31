# gemini-notes-mcp

A small [MCP](https://modelcontextprotocol.io) server for VS Code and Copilot. It can ask Gemini a question with **your own** Google AI Studio key and keep notes in a local SQLite file. It is a demo for the AI for IT series on the ARAI AIML YouTube channel.

Personal project: made-up sample text only, no employer or client material.

## Tools

| Tool | What it does |
|---|---|
| `ask_gemini` | Sends a prompt to Gemini and returns the answer |
| `save_note` | Saves a title and text in the local database |
| `search_notes` | Finds saved notes that contain a word |
| `summarize_notes` | Asks Gemini for a five-line summary of matching notes |

## Set up

```
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
sh scripts/install-hooks.sh
```

1. Create a key at https://aistudio.google.com/api-keys with your personal Google account.
2. Open this folder in VS Code. `.vscode/mcp.json` asks for the key in a password box when the server starts, so it never goes in a file.
3. In Copilot chat, choose Agent mode and use the tools.

Or from a terminal: `GEMINI_API_KEY=... .venv/bin/gemini-notes-mcp`.

The model name defaults to the one in [Google's quickstart](https://aistudio.google.com/docs/get-started). Set `GEMINI_MODEL` to change it. Check Google's terms for the free tier before sending anything beyond made-up text.

## Safety

Read [SECURITY.md](SECURITY.md). Short version: the key stays in the environment, notes live in `~/.gemini-notes-mcp/notes.db` outside the repository, and a pre-commit hook blocks keys and your own deny-list words.

License: MIT.
