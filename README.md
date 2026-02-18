# ResponseRally – AI Research & Benchmarking Suite

ResponseRally is a production-ready MVP that compares AI model responses side-by-side across multiple providers using a single prompt.

## Stack

- **Backend**: FastAPI + asyncio + httpx
- **Frontend**: React + Vite + Tailwind CSS
- **Session state only**: no persistent database

## Features

- Fan-out prompt to 4 providers in parallel (`openai`, `gemini`, `mistral`, `deepseek`)
- Provider-level fault tolerance (one failure does not break the request)
- Metrics per provider:
  - latency
  - token_count (estimated)
  - response length
  - status + error
- Timeout + retry with exponential backoff
- Async semaphore for rate control
- Side-by-side UI cards with:
  - status badge
  - metrics
  - response text
  - mark-as-best toggle
  - hide/show provider toggle
  - loading spinner and per-provider error rendering

## Folder Structure

```text
backend/
  app/
    config.py
    main.py
    schemas.py
    services/providers.py
  requirements.txt
  .env.example
frontend/
  src/
    components/ProviderCard.jsx
    App.jsx
    main.jsx
    index.css
  package.json
  vite.config.js
  tailwind.config.js
```

## Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# add API keys
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup

```bash
cd frontend
npm install
# optional: set VITE_API_BASE_URL if backend is remote
npm run dev -- --host 0.0.0.0 --port 5173
```

## API

### `POST /compare`

Request:

```json
{
  "prompt": "Explain retrieval augmented generation in simple terms"
}
```

Response:

```json
{
  "prompt": "...",
  "results": [
    {
      "provider": "openai",
      "text": "...",
      "latency": 1.232,
      "token_count": 168,
      "length": 890,
      "status": "success",
      "error": null
    }
  ]
}
```

## Security Notes

- API keys are server-side only via `.env`
- Frontend never receives provider keys
- Failures are isolated and returned per provider
