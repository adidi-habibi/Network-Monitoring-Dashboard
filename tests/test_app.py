import pytest
from app import app,status
@pytest.fixture
def client(tmp_path):
    app.config.update(TESTING=True,DATABASE=str(tmp_path/'test.sqlite'))
    return app.test_client()
def test_status():
    assert [status(x) for x in (None,100,99)]==['Offline','Warning','Online']
def test_dashboard(client):
    r=client.get('/',follow_redirects=True)
    assert r.status_code==200 and b'Backup Server' in r.data

def test_check(client):
    assert client.post('/check',data={'mode':'demo'}).status_code==302
    assert client.get('/').status_code==200

def test_export(client):
    client.post('/check',data={'mode':'demo'})
    r=client.get('/export'); assert r.status_code==200 and b'Core Router' in r.data
