# Examples

Runnable code for each part of the guide. Every script is shown on its guide page.
You need Python 3.12 or newer.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r examples/requirements.txt
export OPENAI_API_KEY=...   # only for examples that call a hosted model
python examples/01-foundations/<script>.py
```

Keys are always read from environment variables. Never commit them.
