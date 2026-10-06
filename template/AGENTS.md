# Instructions for agents

- Use `just --list` to find available development targets
- Before committing `.py`, `.ts` `html` `.svelte` changes, run `just format` and `just checks`
- Don't edit `pyproject.toml` directly, use `uv` manage dependencies
- Don't edit `package.json` directly, use `pnpm` to manage dependencies

## Approach

- Think before acting. Read existing files before writing code.
- Be concise in output but thorough in reasoning.
- Prefer editing over rewriting whole files.
- Do not re-read files you have already read unless the file may have changed.
- Test your code before declaring done.
- No sycophantic openers or closing fluff.
- Keep solutions simple and direct.
- User instructions always override this file.

## Python backend

- Write pythonic, easy to read, easy to reason about, python code
- Use a simple, modular and well architectured folder structure.
