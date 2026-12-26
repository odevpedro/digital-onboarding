# Contrato do simulador de validação

O simulador local permite testar a resposta do núcleo sem iniciar o banco ou a aplicação Spring. A decisão de negócio e a disponibilidade do serviço são sinais independentes.

| MOCK_RESULTADO | HTTP | Comportamento |
|---|---|---|
| APROVADO | 200 | Validação concluída com aprovação |
| REPROVADO | 200 | Validação concluída com reprovação |
| INDISPONIVEL | 503 | Requisição sem decisão de negócio |

O grupo suportado é o 100. O simulador devolve o valor de `X-Correlation-Id` no campo `correlationId`. Um grupo inválido gera HTTP 400.

## Reproduzir no Git Bash

```bash
docker compose up --build --wait --wait-timeout 60 nucleo-validacao-mock
curl -i -H 'Content-Type: application/json' -H 'X-Correlation-Id: demo-1' -d '{"idGrupoValidacao":100}' http://localhost:8081/api/nucleo-validacao/executar
docker compose stop nucleo-validacao-mock
```

Execute `python -m unittest discover -s nucleo-validacao-mock -v` para validar o contrato em uma porta temporária. A CI também testa a resposta HTTP do contêiner. O teste não depende de credenciais nem confirma uma integração com o núcleo real.
