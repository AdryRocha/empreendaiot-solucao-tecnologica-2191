#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
{
 echo 'SOLUCAO TECNOLOGICA - aluno-2191'; date -u
 docker compose ps
 docker history minha-app-cloud:2191-v1.0.0
 docker compose exec -T api whoami
 curl -v http://localhost:8080/health
 curl -v -X PUT -H 'Content-Type: application/json' -d '{}' http://localhost:8080/itens/2191
 cat evidencias_ingestao_2191.txt
 docker compose logs --no-color --timestamps consumidor
 docker compose exec -T rabbitmq rabbitmqctl list_queues name messages
 curl -v http://localhost:8080/resumo
 echo
} 2>&1 | tee evidencias_final_2191.txt
