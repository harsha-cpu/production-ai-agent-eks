from app.agent import retrieve, answer

def test_retrieval():
    assert retrieve('CrashLoopBackOff')[0][0] == 'crashloop.md'

def test_mock(monkeypatch):
    monkeypatch.setenv('AGENT_MODE', 'mock')
    assert answer('OOMKilled')['mode'] == 'mock'

def test_missing():
    assert retrieve('zzzzzzzz') == []
