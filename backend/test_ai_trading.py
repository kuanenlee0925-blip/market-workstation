import asyncio
import json

import pytest

from backend import ai_trading
from backend.paper import Paper, reference_events
from backend.store import Store


@pytest.mark.parametrize(('provider', 'action', 'reason'), [
    (dict(status='completed', raw='{"decision":"buy","explanation":"SMA crossed up."}'), 'order queued', ''),
    (dict(status='completed', raw='{"decision":"buy","explanation":"   "}'), 'skipped', 'Invalid'),
    (dict(status='completed', raw='{"decision":"sell","explanation":"Check mismatch."}'), 'skipped', 'downward'),
    (dict(error='Controlled provider timeout'), 'skipped', 'timeout'),
])
def test_confirmed_crossover_through_review_and_simulated_fill(monkeypatch, tmp_path, provider, action, reason):
    store = Store(tmp_path/'ai.sqlite')
    paper = Paper(store.db)
    events = reference_events()
    clock = [events[0]['source_time'] - 1]
    monkeypatch.setattr(ai_trading.time, 'time', lambda: clock[0])
    identifier = paper.create('AAPL')
    paper.strategy(identifier, True, ai=True)
    for event in events[:6]:
        store.ingest(dict(id='AAPL', time=event['source_time']*1000, price=event['price']), event['received_time'])
    clock[0] = events[5]['received_time']
    paper.process(identifier, store.observations('AAPL'))
    assert paper.orders(identifier) == []

    async def request(context):
        assert context['market_source'] == 'synthetic test arrivals'
        assert context['signal']['crossover'] == 'up'
        assert context['observation']['sequence'] == 6
        assert context['bars'][-1]['close'] == 19
        assert context['account']['quantity'] == 0
        return provider

    monkeypatch.setattr(ai_trading, 'request_review', request)
    reviews = ai_trading.Reviews(paper, store, fixture=True)
    result = asyncio.run(reviews.next(identifier))
    assert result['action'] == action
    assert reason in result.get('reason', '')
    assert asyncio.run(reviews.next(identifier)) is None
    event = events[6]
    store.ingest(dict(id='AAPL', time=event['source_time']*1000, price=event['price']), event['received_time'])
    paper.process(identifier, store.observations('AAPL'))
    account = paper.view(identifier)
    assert account['summary']['quantity'] == (4 if action == 'order queued' else 0)
    assert account['summary']['cash'] == (996 if action == 'order queued' else 1000)
    assert account['reviews'][0]['result'] == result
    store.db.close()


def test_audio_provider_failure_uses_no_replacement(monkeypatch):
    monkeypatch.setenv('OPENAI_API_KEY', 'offline-fixture')

    class Client:
        def __init__(self, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, url, **kwargs):
            session = json.loads(kwargs['files']['session'][1])
            assert session['type'] == 'realtime'
            assert 'synthetic' in session['instructions']
            return ai_trading.httpx.Response(503)

    monkeypatch.setattr(ai_trading.httpx, 'AsyncClient', Client)
    with pytest.raises(ValueError, match='HTTP 503'):
        asyncio.run(ai_trading.speech_answer('v=0\r\n', {'market_source': 'synthetic'}))
