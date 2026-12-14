from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_api(monkeypatch):
    monkeypatch.setenv('AGENT_API_KEY', 'test-key')
    monkeypatch.setenv('AGENT_MODE', 'mock')
    assert client.get('/healthz').status_code == 200
    assert client.post('/ask', json={'question':'OOMKilled'}).status_code == 401
    response = client.post('/ask', headers={'X-API-Key':'test-key'}, json={'question':'OOMKilled'})
    assert response.status_code == 200
    assert 'memory.md' in response.json()['sources']

def test_missing_key(monkeypatch):
    monkeypatch.delenv('AGENT_API_KEY', raising=False)
    assert client.post('/ask', json={'question':'OOMKilled'}).status_code == 503
