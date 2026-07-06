import { type Page, type Locator, expect } from "@playwright/test";

export class ClientesPage {
  readonly inputNome: Locator;
  readonly inputEndereco: Locator;
  readonly btnSalvar: Locator;
  readonly msgErro: Locator;
  readonly itens: Locator;

  constructor(private readonly page: Page) {
    this.inputNome = page.getByTestId("input-nome");
    this.inputEndereco = page.getByTestId("input-endereco");
    this.btnSalvar = page.getByTestId("btn-salvar");
    this.msgErro = page.getByTestId("msg-erro");
    this.itens = page.getByTestId("item-cliente");
  }

  async abrir() {
    await this.page.goto("/clientes");
    await expect(this.inputNome).toBeVisible();
  }

  async preencher(nome: string, endereco: string) {
    await this.inputNome.fill(nome);
    await this.inputEndereco.fill(endereco);
  }

  async cadastrar(nome: string, endereco: string) {
    await this.preencher(nome, endereco);
    await this.btnSalvar.click();
  }

  async cadastrarComEnter(nome: string, endereco: string) {
    await this.preencher(nome, endereco);
    await this.inputEndereco.press("Enter");
  }

  async recarregar() {
    await this.page.reload();
  }

  localizarItem(texto: string | RegExp) {
    return this.itens.filter({ hasText: texto });
  }
}
