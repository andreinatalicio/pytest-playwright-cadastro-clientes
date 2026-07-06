# Relatório de testes

Resultado dos testes automatizados (backend `pytest`, frontend `Playwright`):
escopo coberto, riscos não cobertos, defeitos encontrados e próximos passos.

## Escopo coberto

**Backend (contrato de API via `TestClient`):**

- Listagem: 200, lista vazia, ordenação por id, formato dos itens.
- Criação válida: corpo com id/dados, persistência, acentuação e unicode.
- Validação de entrada: campo ausente, nulo, tipo inválido, vazio e em branco.
- Payload malformado e bordas HTTP (404 rota inexistente, 405 método).
- Segurança: injeção de SQL tratada como texto.
- Contrato de schema do retorno (jsonschema): `POST` e `GET` validados contra o
  schema de cliente e de lista.
- Cobertura de `app.py`: **100%** (gate mínimo de 90%).

**Frontend (E2E no browser real, sem mocks):**

- Fluxo principal: cadastro aparece na lista, persiste após reload, múltiplos
  cadastros, submit via tecla Enter.
- Cenário negativo: botão desabilitado com campos vazios/um campo/em branco,
  habilita só com ambos, mensagem de erro ausente ao abrir.

**Carga (k6):**

- `GET` e `POST /clientes` sob até 10 usuários virtuais, com thresholds de erro
  (< 1%) e latência (p95 < 500ms).

## Riscos não cobertos

- Sem camada unitária/de componente no front: a lógica de `trim`/habilitar botão
  só é exercida via E2E (lento).
- Concorrência/duplo-submit, acessibilidade e XSS de UI ficaram fora do escopo
  funcional atual.
- E2E roda só em Chromium (sem Firefox/WebKit).
- Cobertura de código não é medida no frontend.
- Normalização de dados (`trim` ao salvar) não é validada ponta a ponta.
- Teste de carga é um cenário simples (10 VUs); não há baseline de performance
  sob carga alta ou de estresse.

## Defeitos encontrados

| #   | Defeito                                            | Severidade | Detectado por    |
| --- | ------------------------------------------------- | ---------- | ---------------- |
| 1   | Backend sem CORS quebra a integração front/API    | Crítica    | E2E (Playwright) |
| 2   | POST /clientes responde 200 em vez de 201         | Média      | Backend (pytest) |
| 3   | API aceita/persiste nome/endereço vazios ou branco| Alta       | Backend (pytest) |
| 4   | Front não trata falha de rede (falha silenciosa)  | Alta       | E2E (Playwright) |

### 1. Backend sem CORS

**Evidência:** os testes de `Fluxo principal` falham (cliente nunca aparece na
lista); console do browser: `blocked by CORS policy: No 'Access-Control-Allow-Origin'
header` / `POST http://localhost:8000/clientes -> net::ERR_FAILED`.

**Causa raiz:** `backend/app.py` não registra `CORSMiddleware`; o front (`:3000`)
chama a API (`:8000`) em outra origem e o browser bloqueia. Os testes `pytest` não
pegam (rodam in-process, sem browser).

**Correção:**

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])
```

### 2. POST responde 200 em vez de 201

**Evidência:** `test_criacao_retorna_recurso_criado`: `assert 200 == 201`.

**Causa raiz:** em `app.py`, `@app.post("/clientes")` não define `status_code`
(FastAPI usa 200); criação de recurso deveria ser 201.

**Correção:** `@app.post("/clientes", status_code=201)`.

### 3. API aceita nome/endereço vazios ou em branco

**Evidência:** `test_campo_vazio_ou_em_branco_e_rejeitado` e
`test_invalido_nao_persiste_no_banco` falham: `{'nome': '   ', 'endereco': '   '}`
responde 200 e é gravado no banco.

**Causa raiz:** em `app.py`, `ClienteIn` só exige `str` (aceita `""`/`"   "`) e a
rota insere sem validar conteúdo.

**Correção:** validar no modelo (rejeita branco e normaliza):

```python
from pydantic import field_validator

@field_validator("nome", "endereco")
@classmethod
def nao_pode_ser_branco(cls, v: str) -> str:
    if not v.strip():
        raise ValueError("obrigatorio")
    return v.strip()
```

### 4. Front não trata falha de rede

**Evidência:** `unhandledRejection: TypeError: Failed to fetch` em
`page.tsx:15` (`carregar`) e `page.tsx:29` (`salvar`); ao falhar, a tela não
mostra erro e o form é limpo como se tivesse salvo.

**Causa raiz:** em `frontend/app/clientes/page.tsx`, `carregar()`/`salvar()` não
checam `resp.ok` nem usam try/catch.

**Correção:** envolver o `fetch` em try/catch, checar `resp.ok`, exibir `msg-erro`
e limpar os campos só em caso de sucesso.

## Próximos passos

- Marcar os defeitos conhecidos como `xfail` (pytest) e `test.fail()` (Playwright)
  para o CI distinguir regressão nova de bug já mapeado (hoje a suíte já nasce
  vermelha).
- Corrigir os 4 defeitos acima (CORS, 201, validação de branco, tratamento de erro
  no front).
- Adicionar camada de teste de componente no front e medir sua cobertura.
- Ampliar o E2E para outros navegadores quando o fluxo estabilizar.
