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

Daily job logs: *(link after deploy)*

Screenshot: *(Playground — How do I add a YouTube video?)*
