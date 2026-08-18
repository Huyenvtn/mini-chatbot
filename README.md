# mini-chatbot

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.sample .env   # set OPENAI_API_KEY
```

## Scrape

```powershell
python -m scrape
```

Output: `data/articles/*.md`

## Upload md files to Vector Store

```powershell
python -m upload
python -m upload --limit 1      # debug: 1 file
```

After first run, copy `VECTOR_STORE_ID` from output into `.env`.

Chunking (~800 tokens/chunk). Logs: files + estimated chunks in `logs/last_upload.json`.
