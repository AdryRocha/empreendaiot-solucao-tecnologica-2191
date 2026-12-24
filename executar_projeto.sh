#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Gera credenciais locais sem imprimi-las; preserva em novas execuções.
if [ ! -f .env ]; then
  umask 077
  printf 'BROKER_USER=lab2191\nBROKER_PASSWORD=%s\n' "$(python3 -c 'import secrets; print(secrets.token_hex(24))')" > .env
fi
docker compose build api
docker compose run --rm --no-deps api python -m pytest -v
docker compose up -d
# O simulador espera o broker; executar somente uma vez por base nova.
docker compose run --rm consumidor python -u simulador_iot.py | tee evidencias_ingestao_2191.txt
for i in $(seq 1 60); do
  if curl -fsS http://localhost:8080/resumo | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["recebidos"]>=7' 2>/dev/null; then break; fi
  sleep 2
done
bash gerar_evidencias.sh
