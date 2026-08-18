# mini-chatbot

Setup:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.sample .env
```

Run:

```powershell
python -m scrape
python -m upload
python main.py
```

```powershell
docker build -t mini-chatbot .
docker run -e API_KEY=... -e VECTOR_STORE_ID=... mini-chatbot
```

Chunking: OpenAI auto (~800 tokens/chunk).

Daily job logs: https://dashboard.render.com/cron/crn-da29i2ou01pc73avns90/logs

Screenshot: ![How do I add a YouTube video?](docs/playground.png)