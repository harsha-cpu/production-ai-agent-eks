import logging
import os
import secrets
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
from app.agent import answer

app = FastAPI(title='AI DevOps Runbook Assistant', version='0.1.0')
REQUESTS = Counter('agent_requests_total', 'Agent requests', ['outcome'])
LATENCY = Histogram('agent_request_seconds', 'Agent request latency')

class Query(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

@app.get('/healthz')
def health():
    return {'status': 'ok'}

@app.get('/metrics')
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post('/ask')
def ask(query: Query, x_api_key: str = Header(default='')):
    key = os.getenv('AGENT_API_KEY', '')
    if not key:
        raise HTTPException(503, 'API key not configured')
    if not secrets.compare_digest(x_api_key.encode(), key.encode()):
        raise HTTPException(401, 'Unauthorized')
    with LATENCY.time():
        try:
            result = answer(query.question)
        except Exception:
            logging.error('Agent inference failed')
            REQUESTS.labels('error').inc()
            raise HTTPException(502, 'Agent inference unavailable')
        REQUESTS.labels('success').inc()
        return result
