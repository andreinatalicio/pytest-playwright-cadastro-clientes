"use client";
import { useEffect, useState } from "react";

type Cliente = { id: number; nome: string; endereco: string };

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function ClientesPage() {
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [nome, setNome] = useState("");
  const [endereco, setEndereco] = useState("");
  const [erro, setErro] = useState("");

  async function carregar() {
    const resp = await fetch(`${API_URL}/clientes`);
    setClientes(await resp.json());
  }

  useEffect(() => {
    carregar();
  }, []);

  async function salvar() {
    setErro("");
    if (!nome.trim() || !endereco.trim()) {
      setErro("Nome e endereço são obrigatórios.");
      return;
    }
    await fetch(`${API_URL}/clientes`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ nome, endereco }),
    });
    setNome("");
    setEndereco("");
    await carregar();
  }

  const podeSalvar = nome.trim() !== "" && endereco.trim() !== "";

  return (
    <main>
      <h1>Clientes</h1>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          salvar();
        }}
      >
        <input
          data-testid="input-nome"
          placeholder="Nome"
          value={nome}
          onChange={(e) => setNome(e.target.value)}
        />
        <input
          data-testid="input-endereco"
          placeholder="Endereço"
          value={endereco}
          onChange={(e) => setEndereco(e.target.value)}
        />
        <button data-testid="btn-salvar" type="submit" disabled={!podeSalvar}>
          Salvar
        </button>
      </form>
      {erro && <p data-testid="msg-erro">{erro}</p>}
      <ul data-testid="lista-clientes">
        {clientes.map((c) => (
          <li key={c.id} data-testid="item-cliente">
            {c.nome} - {c.endereco}
          </li>
        ))}
      </ul>
    </main>
  );
}
