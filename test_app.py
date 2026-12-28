from app import app

client = app.test_client()


def test_health_7011():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["aluno_id"] == "aluno-7011"
    assert resp.headers["X-Aluno-ID"] == "aluno-7011"


def test_put_sem_nome_retorna_400():
    resp = client.put("/itens/1", json={})
    assert resp.status_code == 400


def test_put_valido_retorna_200():
    resp = client.put("/itens/1", json={"nome": "sensor"})
    assert resp.status_code == 200


def test_resumo_7011():
    resp = client.get("/resumo")
    assert resp.status_code == 200
    dados = resp.get_json()
    assert dados["device_id"] == "sensor-7011"
    assert dados["duplicados_ignorados"] == 1
    assert dados["enviados_dlq"] == 1
