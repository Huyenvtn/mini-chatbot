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

Output: `data/articles/*.md` (≥30 articles from Zendesk API).