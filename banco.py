# SQLite compartilhado por volume; transações precedem o ACK.
import os, sqlite3
from contextlib import contextmanager
from modelo_ia import anomalia

@contextmanager
def conectar():
    c = sqlite3.connect(os.getenv('DB_PATH', '/dados/eventos.db'), timeout=30)
    try:
        with c:
            c.execute('CREATE TABLE IF NOT EXISTS eventos (event_id TEXT PRIMARY KEY, device_id TEXT, temperatura REAL, anomalia INTEGER)')
            c.execute('CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY, resultado TEXT, bruto TEXT)')
            c.execute('CREATE TABLE IF NOT EXISTS itens (id TEXT PRIMARY KEY, nome TEXT)')
            yield c
    finally:
        c.close()

def processar(evento, bruto=None):
    # A chave primária garante deduplicação inclusive após reinício.
    with conectar() as c:
        cur = c.execute('INSERT OR IGNORE INTO eventos VALUES (?,?,?,?)', (evento['event_id'], evento['device_id'], evento['temperatura'], anomalia(evento['temperatura'])))
        resultado = 'processado' if cur.rowcount else 'duplicado'
        c.execute('INSERT INTO auditoria(resultado,bruto) VALUES (?,?)', (resultado, bruto))
    return resultado

def invalido(bruto=None):
    with conectar() as c:
        c.execute('INSERT INTO auditoria(resultado,bruto) VALUES (?,?)', ('invalido', bruto))

def resumo():
    with conectar() as c:
        c.execute('BEGIN')
        cont = dict(c.execute('SELECT resultado, COUNT(*) FROM auditoria GROUP BY resultado'))
        n, a = c.execute('SELECT COUNT(*), COALESCE(SUM(anomalia),0) FROM eventos').fetchone()
    return dict(aluno_id='aluno-2191', device_id='device-2191', recebidos=sum(cont.values()), processados=n, duplicados=cont.get('duplicado',0), invalidos=cont.get('invalido',0), anomalias=a)
