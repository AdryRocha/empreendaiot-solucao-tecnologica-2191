# Testes independentes do broker para lógica, persistência e contrato HTTP.
import pytest
from app import app
from banco import processar, invalido, resumo
from consumidor import validar, receber
from modelo_ia import anomalia
from unittest.mock import Mock, patch

@pytest.fixture(autouse=True)
def banco_temporario(tmp_path, monkeypatch):
    monkeypatch.setenv('DB_PATH', str(tmp_path/'teste.db'))

def evento(t=23):
    return dict(event_id='2191-1', device_id='device-2191', temperatura=t)

def test_health():
    assert app.test_client().get('/health').json['aluno_id']=='aluno-2191'

def test_http():
    c=app.test_client()
    assert c.put('/itens/2191',json={'nome':'simulado'}).status_code==200
    assert c.put('/itens/2191',json={}).status_code==400
    assert c.put('/itens/2191',json={'nome':False}).status_code==400

def test_pipeline():
    assert processar(evento())=='processado'
    assert processar(evento())=='duplicado'
    invalido()
    assert resumo()['processados']==1
    assert resumo()['recebidos']==3
    assert app.test_client().get('/resumo').json['duplicados']==1

def test_validacao():
    assert validar(evento())
    for t in ['erro', True, float('nan'), 101]:
        assert not validar(evento(t))

def test_ia():
    assert anomalia(23)==0
    assert anomalia(65)==1

def test_ack():
    ch=Mock(); method=Mock()
    with patch('consumidor.processar', side_effect=RuntimeError('falha simulada')):
        with pytest.raises(RuntimeError):
            receber(ch,method,None,b'{"event_id":"2191-1","device_id":"device-2191","temperatura":23}')
    ch.basic_ack.assert_not_called()

def test_dlq():
    ch=Mock(); method=Mock()
    receber(ch,method,None,b'json invalido')
    ch.basic_nack.assert_called_once_with(method.delivery_tag,requeue=False)
    ch.basic_ack.assert_not_called()
