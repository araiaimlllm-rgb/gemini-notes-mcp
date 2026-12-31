# Security

## Rules for this repository

- Personal project. It holds only my own code and made-up sample text. No employer or client code, data, names, screens or tools, ever.
- No secrets in git. The API key comes from the `GEMINI_API_KEY` environment variable or VS Code's password prompt. `.env` files and database files are ignored.
- The server never logs, prints or returns the key. Error messages do not include SDK error text.
- Inputs are length-limited, SQL is parameterized, and notes are stored outside the repository by default (`~/.gemini-notes-mcp/notes.db`).
- The server runs over stdio only. It opens no network port.
- Do not save passwords, keys or private data as notes, and do not send them to Gemini.

## If a key leaks

1. Delete the key at https://aistudio.google.com/api-keys and create a new one.
2. Remove it from git history (the old key is already compromised, so rotating comes first).
3. Check usage in AI Studio.

## Reporting a problem

Open a private security advisory on this repository (Security tab, "Report a vulnerability").
