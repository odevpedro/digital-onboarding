import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class MockHandler(BaseHTTPRequestHandler):
    def respond(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/nucleo-validacao/executar":
            return self.respond(404, {"erro": "Rota desconhecida"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                raise ValueError()
            request = json.loads(self.rfile.read(length))
        except ValueError:
            return self.respond(400, {"erro": "Requisicao invalida"})
        if not isinstance(request, dict) or request.get("idGrupoValidacao") != 100:
            return self.respond(400, {"erro": "Esperado grupo 100"})
        result = os.getenv("MOCK_RESULTADO", "APROVADO")
        if result not in ("APROVADO", "REPROVADO"):
            return self.respond(503, {"erro": "Nucleo indisponivel"})
        self.respond(200, {
            "idGrupoSolicitacao": 1,
            "idGrupoValidacao": 100,
            "nomeGrupoValidacao": "ABERTURA_CONTA_CORRENTE",
            "estadoGrupo": "FINALIZADO_SUCESSO",
            "resultadoNegocioGrupo": result,
            "mensagemGrupoValidacao": "Resultado simulado: " + result,
            "correlationId": self.headers.get("X-Correlation-Id"),
            "validacoes": [],
        })

    def do_GET(self):
        self.respond(200, {"status": "UP", "servico": "nucleo-validacao-mock"})

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8081), MockHandler).serve_forever()
