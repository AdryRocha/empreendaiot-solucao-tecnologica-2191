# API stateless: nenhum estado de negócio mantido na memória do Flask.
from flask import Flask, jsonify, request
from banco import conectar, resumo
app = Flask(__name__)

@app.get('/health')
def health():
    return jsonify(status='ok', aluno_id='aluno-2191')

@app.get('/resumo')
def consultar():
    return jsonify(resumo())

@app.put('/itens/<item_id>')
def item(item_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not isinstance(dados.get('nome'), str) or not dados['nome'].strip():
        return jsonify(erro='campo nome obrigatorio', aluno_id='aluno-2191'), 400
    with conectar() as c:
        c.execute('INSERT INTO itens VALUES (?,?) ON CONFLICT(id) DO UPDATE SET nome=excluded.nome', (item_id, dados['nome']))
    return jsonify(id=item_id, nome=dados['nome'], aluno_id='aluno-2191')
