import os
import sqlite3
from contextlib import closing
from fastapi import FastAPI
from pydantic import BaseModel

DB_PATH = os.environ.get("CLIENTES_DB", "teste_bd.sqlite3")

app = FastAPI(title="Cadastro de Clientes")


class ClienteIn(BaseModel):
    nome: str
    endereco: str


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_connection()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cliente (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                endereco TEXT NOT NULL
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup():
    init_db()


@app.post("/clientes")
def criar_cliente(cliente: ClienteIn):
    with closing(get_connection()) as conn:
        cur = conn.execute(
            "INSERT INTO cliente (nome, endereco) VALUES (?, ?)",
            (cliente.nome, cliente.endereco),
        )
        conn.commit()
        novo_id = cur.lastrowid
    return {"id": novo_id, "nome": cliente.nome, "endereco": cliente.endereco}


@app.get("/clientes")
def listar_clientes():
    with closing(get_connection()) as conn:
        rows = conn.execute(
            "SELECT id, nome, endereco FROM cliente ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]
