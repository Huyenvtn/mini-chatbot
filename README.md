# mini-chatbot

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.sample .env
```

```powershell
python -m scrape          # data/articles/*.md
python -m upload          # copy VECTOR_STORE_ID into .env
python main.py            # scrape + upload only new/changed files
```

Chunking: OpenAI auto (~800 tokens/chunk). Counts: `logs/last_upload.json`, `logs/last_sync.json`.

Playground: attach vector store, ask *How do I add a YouTube video?* (screenshot below).
