# pytest-playwright-cadastro-clientes

Testes automatizados da aplicação **Cadastro de Clientes**, cobrindo tanto a
**API** (backend [FastAPI](https://fastapi.tiangolo.com/), testes de contrato com
[pytest](https://docs.pytest.org/)) quanto a **UI** (frontend
[Next.js](https://nextjs.org/), testes end-to-end com
[Playwright](https://playwright.dev/)): listagem de clientes, cadastro via
formulário, validação de campos obrigatórios e persistência.

> O repositório é um monorepo: `backend/` (API + `pytest`) e `frontend/`
> (app Next.js + testes `Playwright`).

## Stack

- [Playwright](https://playwright.dev/) `1.61`: runner E2E do frontend (Chromium)
- [pytest](https://docs.pytest.org/) `8` + [pytest-cov](https://pytest-cov.readthedocs.io/): testes de contrato da API
- [jsonschema](https://python-jsonschema.readthedocs.io/) `4`: validação de schema do retorno da API
- [k6](https://k6.io/) `2`: teste de carga da API
- [FastAPI](https://fastapi.tiangolo.com/) `0.111` + [uvicorn](https://www.uvicorn.org/): API testada (backend)
- [Next.js](https://nextjs.org/) `16` + [React](https://react.dev/) `19`: app testado (frontend)
- [ESLint](https://eslint.org/) `10` (flat config) + [eslint-plugin-playwright](https://github.com/playwright-community/eslint-plugin-playwright) + [eslint-config-prettier](https://github.com/prettier/eslint-config-prettier)
- [Prettier](https://prettier.io/) `3`
- [Ruff](https://docs.astral.sh/ruff/) `0.15`: lint + formatação do backend (equivalente a ESLint + Prettier)
- [husky](https://typicode.github.io/husky/) `9` + [lint-staged](https://github.com/lint-staged/lint-staged) `17`: hooks de pré-commit
- [GitHub Actions](https://docs.github.com/actions): CI (backend + frontend)
- [Node.js](https://nodejs.org/) `20+` e npm; [Python](https://www.python.org/) `3.11+`

## Estratégia de testes (camadas)

Produto é um CRUD fino: o risco está no contrato/validação/persistência da API e
na integração real front/API no browser, não em algoritmos. A pirâmide segue esse
risco:

- **Integração (API), prioridade alta:** `pytest` + `TestClient` contra o SQLite
  real (status codes, validação, payload malformado, 404/405, SQL injection).
  Barato e cobre o núcleo do risco, então concentra o maior esforço.
- **E2E, enxuto nos fluxos críticos:** `Playwright` no browser real, sem mocks
  (cadastro + cenário negativo). Pega o que só aparece no navegador (ex.: CORS).
- **Unitário, sob demanda:** hoje há pouca lógica pura; adicionar quando surgir
  regra de negócio.

## Requisitos

- Node.js 20+ e npm
- Python 3.11+ (funciona a partir do 3.9)

## Instalação

Backend:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt   # ruff (lint/format)
```

Frontend:

```bash
cd frontend
npm ci
npx playwright install chromium
```

## Executando os testes

Backend (`pytest`):

```bash
cd backend
python -m pytest
```

Frontend (`Playwright`):

```bash
cd frontend
npm run test:e2e       # roda a suíte em headless (playwright test)
npm run test:e2e:ui    # abre o modo interativo (UI mode)
```

> O `webServer` do Playwright sobe automaticamente o backend real (uvicorn na
> porta 8000) e o frontend (`next dev` na 3000) antes dos testes. Por isso o
> frontend precisa de um Python com as dependências do backend; por padrão usa
> `../backend/.venv/bin/python` (veja `E2E_PYTHON` em
> [Configuração de ambiente](#configuração-de-ambiente)).

## Relatório HTML

Todo `playwright test` gera um relatório HTML em `frontend/playwright-report/`,
com resultado por spec, trace e contexto dos erros. Para abrir:

```bash
cd frontend
npx playwright show-report
```

## Qualidade de código

Frontend (ESLint + Prettier, escopados aos testes e2e):

```bash
cd frontend
npm run lint:e2e
npm run lint:e2e:fix
npm run format:e2e
npm run format:e2e:check
```

Backend (Ruff, lint + format dos testes):

```bash
cd backend
.venv/bin/ruff check tests/
.venv/bin/ruff format tests/
```

O lint e a formatação também rodam automaticamente em cada commit via
[husky](https://typicode.github.io/husky/) + [lint-staged](https://github.com/lint-staged/lint-staged)
(ESLint/Prettier nos `.ts` do e2e; Ruff nos `.py` de `backend/tests`), e no CI a
cada push/PR (ver `.github/workflows/tests.yml`).

## Integração contínua (CI)

O workflow `.github/workflows/tests.yml` roda a cada push na `main` e em cada Pull
Request, sempre sobre a **branch do PR**. São cinco jobs, em paralelo:

- **Lint & Format**: ESLint + Prettier (e2e) e Ruff (backend/tests).
- **Backend (API)**: executa os testes de API (`pytest -m "not contract"`) com
  cobertura.
- **Contrato (schema)**: executa os testes de contrato de schema separadamente
  (`pytest -m contract`).
- **Carga (k6)**: sobe a API e roda o teste de carga (`k6 run`) com thresholds.
- **Frontend (Playwright e2e)**: instala as dependências do frontend **e** do
  backend (o `webServer` sobe o uvicorn real), instala o Chromium, executa a
  suíte e publica o relatório HTML como artefato.

## Quality gate

Critérios objetivos exigidos pelo pipeline (um build só é aprovado se **todos**
forem atendidos):

| Critério                         | Regra                                            | Onde é aplicado                          |
| -------------------------------- | ------------------------------------------------ | ---------------------------------------- |
| Testes de API verdes             | Nenhum teste `pytest` (API) falhando             | job **Backend (API)**                    |
| Contrato de schema verde         | Testes de contrato (`pytest -m contract`) verdes | job **Contrato (schema)**                |
| Teste de carga verde             | k6 dentro dos thresholds (erro/latência)         | job **Carga (k6)**                       |
| Testes de frontend verdes        | Nenhum teste `Playwright` falhando               | job **Frontend**                         |
| Cobertura mínima do backend      | **≥ 90%** (`--cov-fail-under=90` no `pytest.ini`)| job **Backend (API)**                    |
| Lint & format                    | ESLint + Prettier (e2e) e Ruff (backend/tests)   | job **Lint & Format**                    |

Cada critério falho reprova o job correspondente e, portanto, o pipeline. Para
tornar o gate **bloqueante em merges**, marque os cinco jobs (`Lint & Format`,
`Backend (API)`, `Contrato (schema)`, `Carga (k6)`, `Frontend (Playwright e2e)`)
como _required status checks_ na branch protection da `main`.

## Teste de carga (k6)

Um teste de carga simples da API está em `backend/load/clientes-load-test.js`
([k6](https://k6.io/)). Ele sobe até 10 usuários virtuais fazendo `GET` e `POST`
em `/clientes`, com critérios de aprovação (thresholds) de erro e latência.

Requer o k6 instalado (`brew install k6`) e o backend rodando:

```bash
cd backend
CLIENTES_DB=k6_load.sqlite3 .venv/bin/python -m uvicorn app:app --port 8000 &
k6 run load/clientes-load-test.js
```

### Interpretação básica do resultado

Exemplo de uma execução local:

```
http_req_duration...: avg=3.19ms  p(95)=5.92ms
http_req_failed.....: 0.00%  0 out of 510
http_reqs...........: 510    16.9/s
checks_succeeded....: 100.00% 510 out of 510
✓ 'p(95)<500'   ✓ 'rate<0.01'
```

Como ler:

- **`http_req_failed`**: taxa de erro. `0.00%` significa que todas as requisições
  responderam com sucesso (threshold: menos de 1%).
- **`http_req_duration` p(95)**: 95% das respostas ficaram abaixo de `5.92ms`, bem
  dentro do limite de `500ms`. Use o `p(95)`/`p(90)`, não a média, porque a média
  esconde picos.
- **`http_reqs`**: vazão (throughput), aqui ~17 req/s (limitada pelo `sleep(1)` e
  pelos 10 VUs do cenário).
- **`checks_succeeded`**: percentual de asserções funcionais que passaram (status
  esperado em cada resposta).

Sinais de gargalo a observar ao aumentar a carga: o `p(95)` subindo de forma
acentuada e/ou o `http_req_failed` passando do threshold indicam saturação
(banco, conexões ou CPU).

## Configuração de ambiente

Nenhuma variável é obrigatória para rodar localmente; todas têm padrão e podem ser
sobrescritas sem alterar o código:

| Chave                 | Padrão                        | Onde           | Descrição                                     |
| --------------------- | ----------------------------- | -------------- | --------------------------------------------- |
| `CLIENTES_DB`         | `teste_bd.sqlite3`            | backend        | Arquivo SQLite usado pela API                 |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000`       | frontend (app) | Base da API que o front consome               |
| `E2E_BASE_URL`        | `http://localhost:3000`       | frontend (e2e) | URL do front usada pelo Playwright            |
| `E2E_PYTHON`          | `../backend/.venv/bin/python` | frontend (e2e) | Python que o `webServer` usa para subir a API |

## Estrutura

```
backend/
├── app.py                       # API FastAPI (GET/POST /clientes)
├── pytest.ini
├── ruff.toml                    # config do Ruff (lint + format)
├── requirements.txt             # deps de runtime + testes (inclui jsonschema)
├── requirements-dev.txt         # ruff
├── load/
│   └── clientes-load-test.js    # teste de carga da API (k6)
└── tests/
    ├── conftest.py              # fixture `client` + isolamento do banco por teste
    ├── test_clientes.py         # testes de contrato (comportamento) da API
    └── test_contrato_schema.py  # validação de schema do retorno (jsonschema)
frontend/
├── app/
│   └── clientes/page.tsx        # cadastro + listagem
├── e2e/
│   ├── scenarios/
│   │   └── clientes.spec.ts     # testes E2E funcionais (fluxo + cenário negativo)
│   └── support/
│       └── pages/
│           └── ClientesPage.ts  # Page Object da tela /clientes
├── eslint.config.mjs            # ESLint (flat) escopado ao e2e
├── .prettierrc.json
├── playwright.config.ts         # projeta Chromium + sobe backend e frontend
└── package.json
.github/workflows/tests.yml      # CI (Lint & Format + backend + frontend)
```

### Convenções dos testes

- **Backend**: agrupados por comportamento em classes (`TestListarClientes`,
  `TestCriarClienteValido`, `TestCriarClienteInvalido`, `TestPayloadMalFormado`,
  `TestBordasDeRota`, `TestSeguranca`); casos de borda via
  `@pytest.mark.parametrize`; nomes descrevem o comportamento esperado.
- **Frontend**: [Page Object](https://playwright.dev/docs/pom) (`ClientesPage`)
  centraliza locators (`data-testid`) e ações (`abrir`, `preencher`, `cadastrar`,
  `cadastrarComEnter`, `localizarItem`); specs organizados em `Fluxo principal` e
  `Cenário negativo`; títulos por intenção do usuário.
- **Anti-flakiness**: uso exclusivo dos `data-testid` e de esperas explícitas
  (assertions auto-retentantes do Playwright), sem `sleep` fixo.

## Massa de teste

- **Backend**: isolamento total por teste. A fixture `client` (em
  `tests/conftest.py`) aponta `CLIENTES_DB` para um arquivo temporário e recarrega
  o módulo da app, garantindo um banco limpo a cada teste.
- **Frontend**: os testes E2E usam um banco dedicado (`e2e_test.sqlite3`, definido
  no `webServer`) e nomes únicos por execução (prefixados com timestamp) filtrados
  na lista, para não colidir com dados de execuções anteriores.
