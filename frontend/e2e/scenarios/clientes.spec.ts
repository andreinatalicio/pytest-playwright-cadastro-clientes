import { test, expect } from "@playwright/test";
import { ClientesPage } from "../support/pages/ClientesPage";

test.describe("Cadastro de Clientes", () => {
  let clientes: ClientesPage;

  test.beforeEach(async ({ page }) => {
    clientes = new ClientesPage(page);
    await clientes.abrir();
  });

  test.describe("Fluxo principal", () => {
    test("cadastra um cliente e ele aparece na lista", async () => {
      const nome = `Cliente E2E ${Date.now()}`;
      const endereco = "Av. Central, 123";

      await clientes.cadastrar(nome, endereco);

      const novoItem = clientes.localizarItem(nome);
      await expect(novoItem, "cliente cadastrado nao apareceu na lista").toBeVisible();
      await expect(novoItem).toContainText(`${nome} - ${endereco}`);

      await expect(clientes.inputNome).toHaveValue("");
      await expect(clientes.inputEndereco).toHaveValue("");
    });

    test("cliente cadastrado permanece apos recarregar a pagina", async () => {
      const nome = `Persistente ${Date.now()}`;
      const endereco = "Rua Firme, 1";

      await clientes.cadastrar(nome, endereco);
      await expect(clientes.localizarItem(nome)).toBeVisible();

      await clientes.recarregar();
      await expect(clientes.localizarItem(nome)).toBeVisible();
    });

    test("cadastra varios clientes e todos aparecem na lista", async () => {
      const run = `Lote ${Date.now()}`;
      const nomes = [`${run} A`, `${run} B`, `${run} C`];

      for (const nome of nomes) {
        await clientes.cadastrar(nome, "Rua X, 1");
        await expect(clientes.localizarItem(nome)).toBeVisible();
      }

      await expect(clientes.localizarItem(run)).toHaveCount(nomes.length);
    });

    test("cadastra ao submeter com a tecla Enter", async () => {
      const nome = `Enter ${Date.now()}`;

      await clientes.cadastrarComEnter(nome, "Rua Enter, 1");

      await expect(clientes.localizarItem(nome)).toBeVisible();
    });
  });

  test.describe("Cenario negativo", () => {
    test("nao exibe mensagem de erro ao abrir a tela", async () => {
      await expect(clientes.msgErro).toHaveCount(0);
    });

    test("nao permite salvar com os campos vazios", async () => {
      await expect(clientes.btnSalvar).toBeDisabled();
    });

    test("nao permite salvar com apenas um campo preenchido", async () => {
      await clientes.inputNome.fill("Somente nome");
      await expect(clientes.btnSalvar).toBeDisabled();

      await clientes.inputNome.fill("");
      await clientes.inputEndereco.fill("Somente endereco");
      await expect(clientes.btnSalvar).toBeDisabled();
    });

    test("nao permite salvar com campos apenas em branco", async () => {
      await clientes.preencher("   ", "   ");
      await expect(clientes.btnSalvar).toBeDisabled();

      await expect(clientes.localizarItem(/^\s+-\s+$/)).toHaveCount(0);
    });

    test("permite salvar somente com ambos os campos preenchidos", async () => {
      await expect(clientes.btnSalvar).toBeDisabled();

      await clientes.preencher("Maria", "Rua das Flores, 100");

      await expect(clientes.btnSalvar).toBeEnabled();
    });
  });
});
