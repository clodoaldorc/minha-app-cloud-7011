import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
ALUNO_ID = "aluno-7011"
RESUMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumo_7011.json")


@app.after_request
def header_aluno(resp):
    resp.headers["X-Aluno-ID"] = ALUNO_ID
    return resp


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "aluno_id": ALUNO_ID}), 200


@app.route("/itens/<item_id>", methods=["PUT"])
def upsert_item(item_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or "nome" not in dados:
        return jsonify({"erro": "campo 'nome' obrigatorio"}), 400
    return jsonify({"id": item_id, "nome": dados["nome"]}), 200


@app.route("/resumo", methods=["GET"])
def resumo():
    if not os.path.exists(RESUMO):
        return jsonify({"erro": "resumo ainda nao gerado"}), 404
    with open(RESUMO) as f:
        return jsonify(json.load(f)), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
