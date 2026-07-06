import pytest
from jsonschema import validate

# Marca todos os testes deste arquivo como "contract" (rodados separadamente).
pytestmark = pytest.mark.contract

CLIENTE_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "nome": {"type": "string"},
        "endereco": {"type": "string"},
    },
    "required": ["id", "nome", "endereco"],
    "additionalProperties": False,
}

LISTA_SCHEMA = {"type": "array", "items": CLIENTE_SCHEMA}


class TestContratoSchema:
    def test_post_retorna_cliente_no_schema(self, client):
        resp = client.post("/clientes", json={"nome": "Ana", "endereco": "Rua A, 1"})
        validate(instance=resp.json(), schema=CLIENTE_SCHEMA)

    def test_get_retorna_lista_no_schema(self, client):
        client.post("/clientes", json={"nome": "Ana", "endereco": "Rua A, 1"})
        client.post("/clientes", json={"nome": "Bruno", "endereco": "Rua B, 2"})
        validate(instance=client.get("/clientes").json(), schema=LISTA_SCHEMA)

    def test_lista_vazia_e_valida_no_schema(self, client):
        validate(instance=client.get("/clientes").json(), schema=LISTA_SCHEMA)
