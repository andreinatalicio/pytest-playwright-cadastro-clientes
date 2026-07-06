# Uso de IA neste projeto

Registro do apoio de IA na construção da suíte de testes,
ferramentas de qualidade, CI e documentação. O código da aplicação
(`backend/app.py` e `frontend/app/clientes/page.tsx`) **não** foi alterado por IA,
por decisão de manter os defeitos expostos pelos testes.

## Prompts e comandos relevantes

Fluxo pedido ao assistente, em ordem:

1. Explorar o frontend e sugerir cenários de teste (bordas, segurança, etc.).
2. Revisões de boas práticas (Page Object, describe/test, nomes de funções/testes).
3. Revisões do CI (GitHub Actions) que roda testes de back e front em push na `main` e em PR.
4. Escrever o `README.md` num formato de referência informado.
5. Avaliar o projeto (pirâmide, risco, cobertura) e sugerir melhorias.
6. Documentar estratégia de camadas, quality gate e o `TEST_REPORT.md`.

Comandos principais executados com apoio da IA:

```bash
npx playwright install chromium   # browser do Playwright
npx playwright test               # e2e
python -m pytest --cov=app        # backend + cobertura
```

## Trechos gerados por IA

- Testes E2E: `frontend/e2e/scenarios/clientes.spec.ts`.
- Page Object: `frontend/e2e/support/pages/ClientesPage.ts`.
- Teardown de massa e ajustes: `frontend/e2e/support/global-teardown.ts` e
  `frontend/playwright.config.ts`.
- CI e gate de cobertura: `.github/workflows/tests.yml` e `backend/pytest.ini`.
- Documentação: `README.md`, `TEST_REPORT.md`, este `AI_USAGE.md`.

## Revisão crítica: problemas encontrados e correções

Problemas reais detectados durante o trabalho e como foram resolvidos:

- **Teste de semântica instável.** `getByRole("list")` num `<ul>` vazio dava
  "hidden". Correção: usar `toBeAttached()` e escopar em `main` para não casar com
  o overlay de erro do Next em dev.
- **CI do frontend precisava do backend.** O `webServer` do Playwright sobe o
  uvicorn real. Correção: instalar Python + deps do backend no job do frontend e
  apontar `E2E_PYTHON`.
- **Banco do E2E acumulava entre execuções.** Correção: banco único por run
  (`e2e_test_<timestamp>.sqlite3`) removido no `globalTeardown`, liberando o
  paralelismo.

## Justificativa técnica das decisões finais

- **Sem mocks no E2E.** Exercitar a integração real (front, API, SQLite) foi o que
  revelou o defeito de CORS, invisível a testes mockados ou ao `pytest` in-process.
- **Testes afirmam o contrato correto e falham de propósito.** Onde a aplicação
  diverge, o teste falha em vez de afrouxar a asserção. O teste vira especificação,
  não retrato do bug atual. Por isso a aplicação não foi corrigida.
- **Page Object.** Centraliza locators (`data-testid`) e ações; muda em um lugar só
  quando a UI muda. Mantido simples por serem testes E2E.
- **Quality gate objetivo.** Testes verdes em back e front, cobertura de backend
  >= 90% (`--cov-fail-under`), e lint/format no CI. Critérios mensuráveis, não
  subjetivos.
- **Estratégia de camadas por risco.** O produto é um CRUD fino; o risco está no
  contrato/persistência da API e na integração real no browser, então o esforço
  vai para integração (backend) e E2E dos fluxos críticos, com unit sob demanda.
