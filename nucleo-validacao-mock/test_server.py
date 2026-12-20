import json
import os
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from unittest.mock import patch

from server import MockHandler


class ContractTest(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), MockHandler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.address = server.server_address

    def post(self, payload):
        conn = HTTPConnection(*self.address, timeout=3)
        self.addCleanup(conn.close)
        conn.request("POST", "/api/nucleo-validacao/executar", payload,
                     {"X-Correlation-Id": "sim-1", "Content-Type": "application/json"})
        response = conn.getresponse()
        return response.status, json.load(response)

    def test_decisions(self):
        for result in ("APROVADO", "REPROVADO"):
            with self.subTest(result=result), patch.dict(os.environ, MOCK_RESULTADO=result):
                status, body = self.post('{"idGrupoValidacao":100,"parametros":[]}')
                self.assertEqual(status, 200)
                self.assertEqual(body["resultadoNegocioGrupo"], result)
                self.assertEqual(body["idGrupoValidacao"], 100)
                self.assertEqual(body["correlationId"], "sim-1")

    def test_unavailable(self):
        with patch.dict(os.environ, MOCK_RESULTADO="INDISPONIVEL"):
            self.assertEqual(self.post('{"idGrupoValidacao":100}')[0], 503)

    def test_invalid_request(self):
        for payload in ("{", "[]", '{"idGrupoValidacao":200}'):
            self.assertEqual(self.post(payload)[0], 400)
