import pytest


class TestListarClientes:
    def test_listagem_retorna_sucesso(self, client):
        resp = client.get("/clientes")
        assert resp.status_code == 200

    def test_sem_registros_retorna_lista_vazia(self, client):
        resp = client.get("/clientes")
        assert resp.json() == []

    def test_retorna_cadastrados(self, client):
        client.post("/clientes", json={"nome": "Joao", "endereco": "Av. Central, 1"})

        lista = client.get("/clientes").json()
        assert len(lista) == 1
        assert lista[0]["nome"] == "Joao"
        assert lista[0]["endereco"] == "Av. Central, 1"
        assert "id" in lista[0]

    def test_retorna_ordenado_por_id(self, client):
        for nome in ["Ana", "Bruno", "Carla"]:
            client.post("/clientes", json={"nome": nome, "endereco": "Rua X, 1"})

        ids = [c["id"] for c in client.get("/clientes").json()]
        assert ids == sorted(ids)

    def test_cada_item_tem_id_nome_e_endereco(self, client):
        entradas = [
            {"nome": "Ana", "endereco": "Rua A, 1"},
            {"nome": "Bruno", "endereco": "Rua B, 2"},
        ]
        for entrada in entradas:
            client.post("/clientes", json=entrada)

        lista = client.get("/clientes").json()
        assert len(lista) == len(entradas)
        for item, esperado in zip(lista, entradas):
            assert set(item.keys()) == {"id", "nome", "endereco"}
            assert isinstance(item["id"], int)
            assert item["nome"] == esperado["nome"]
            assert item["endereco"] == esperado["endereco"]


class TestCriarClienteValido:
    def test_criacao_retorna_recurso_criado(self, client):
        resp = client.post(
            "/clientes",
            json={"nome": "Maria Silva", "endereco": "Rua das Flores, 100"},
        )
        assert resp.status_code == 201

    def test_retorna_corpo_com_id_e_dados(self, client):
        resp = client.post(
            "/clientes",
            json={"nome": "Maria Silva", "endereco": "Rua das Flores, 100"},
        )
        corpo = resp.json()
        assert isinstance(corpo.get("id"), int) and corpo["id"] >= 1
        assert corpo["nome"] == "Maria Silva"
        assert corpo["endereco"] == "Rua das Flores, 100"

    def test_persiste_no_banco(self, client):
        client.post("/clientes", json={"nome": "Carlos", "endereco": "Rua C, 3"})

        lista = client.get("/clientes").json()
        assert any(c["nome"] == "Carlos" and c["endereco"] == "Rua C, 3" for c in lista)

    def test_preserva_acentuacao_e_unicode(self, client):
        nome = "José da Conceição"
        endereco = "Rua São João, 100 🏠"

        resp = client.post("/clientes", json={"nome": nome, "endereco": endereco})
        corpo = resp.json()
        assert corpo["nome"] == nome
        assert corpo["endereco"] == endereco

        lista = client.get("/clientes").json()
        assert lista[0]["nome"] == nome
        assert lista[0]["endereco"] == endereco


class TestCriarClienteInvalido:
    @pytest.mark.parametrize(
        "payload",
        [
            {"endereco": "Rua Valida, 1"},
            {"nome": "Nome Valido"},
            {},
        ],
    )
    def test_campo_ausente_e_rejeitado(self, client, payload):
        resp = client.post("/clientes", json=payload)
        assert 400 <= resp.status_code < 500

    @pytest.mark.parametrize(
        "payload",
        [
            {"nome": None, "endereco": "Rua Valida, 1"},
            {"nome": "Nome Valido", "endereco": None},
        ],
    )
    def test_campo_nulo_e_rejeitado(self, client, payload):
        resp = client.post("/clientes", json=payload)
        assert 400 <= resp.status_code < 500

    @pytest.mark.parametrize(
        "payload",
        [
            {"nome": 123, "endereco": "Rua Valida, 1"},
            {"nome": "Nome Valido", "endereco": 456},
            {"nome": True, "endereco": "Rua Valida, 1"},
            {"nome": ["lista"], "endereco": "Rua Valida, 1"},
            {"nome": {"x": 1}, "endereco": "Rua Valida, 1"},
        ],
    )
    def test_campo_com_tipo_invalido_e_rejeitado(self, client, payload):
        resp = client.post("/clientes", json=payload)
        assert 400 <= resp.status_code < 500

    @pytest.mark.parametrize(
        "payload",
        [
            {"nome": "", "endereco": "Rua Valida, 1"},
            {"nome": "", "endereco": ""},
            {"nome": "   ", "endereco": "Rua Valida, 1"},
            {"nome": "Nome Valido", "endereco": "   "},
            {"nome": "   ", "endereco": "   "},
            {"nome": "\t", "endereco": "Rua Valida, 1"},
            {"nome": "Nome Valido", "endereco": "\n"},
            {"nome": " \t\n ", "endereco": " \t\n "},
        ],
    )
    def test_campo_vazio_ou_em_branco_e_rejeitado(self, client, payload):
        resp = client.post("/clientes", json=payload)
        assert 400 <= resp.status_code < 500

    @pytest.mark.parametrize(
        "payload",
        [
            {"nome": "", "endereco": ""},
            {"nome": "   ", "endereco": "   "},
            {"nome": "\t\n", "endereco": "\t\n"},
        ],
    )
    def test_invalido_nao_persiste_no_banco(self, client, payload):
        client.post("/clientes", json=payload)
        lista = client.get("/clientes").json()
        assert lista == []


class TestPayloadMalFormado:
    def test_body_ausente_e_rejeitado(self, client):
        resp = client.post("/clientes")
        assert 400 <= resp.status_code < 500

    def test_json_malformado_e_rejeitado(self, client):
        resp = client.post(
            "/clientes",
            content="{isto nao e json valido",
            headers={"Content-Type": "application/json"},
        )
        assert 400 <= resp.status_code < 500


class TestBordasDeRota:
    @pytest.mark.parametrize("metodo", ["delete", "put", "patch"])
    def test_metodo_nao_permitido_e_bloqueado(self, client, metodo):
        resp = getattr(client, metodo)("/clientes")
        assert resp.status_code == 405

    def test_rota_inexistente_retorna_nao_encontrado(self, client):
        resp = client.get("/clientes/1")
        assert resp.status_code == 404


class TestSeguranca:
    def test_valor_tipo_sql_injection_e_tratado_como_texto(self, client):
        malicioso = "Robert'); DROP TABLE cliente;--"

        criado = client.post(
            "/clientes", json={"nome": malicioso, "endereco": "Rua Segura, 1"}
        ).json()
        assert criado["nome"] == malicioso

        client.post("/clientes", json={"nome": "Depois", "endereco": "Rua D, 2"})
        nomes = [c["nome"] for c in client.get("/clientes").json()]
        assert malicioso in nomes
        assert "Depois" in nomes
