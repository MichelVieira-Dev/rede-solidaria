"""Aplicação web da Rede Solidária (FastAPI)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import repositorio
from .database import Database

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="Rede Solidária", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

_db = Database()
_db.init()


def get_db():
    conn = _db.connect()
    try:
        yield conn
    finally:
        conn.close()


def _contexto(request: Request, conn: sqlite3.Connection) -> dict:
    return {
        "request": request,
        "indicadores": repositorio.indicadores(conn),
        "categorias": repositorio.CATEGORIAS,
    }


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    return templates.TemplateResponse(request, "index.html",
        {
            **_contexto(request, conn),
            "familias": repositorio.listar_familias(conn)[:5],
            "doacoes": repositorio.listar_doacoes(conn)[:5],
        },
    )


@app.get("/familias", response_class=HTMLResponse)
def pagina_familias(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    return templates.TemplateResponse(request, "familias.html",
        {**_contexto(request, conn), "familias": repositorio.listar_familias(conn)},
    )


@app.post("/familias")
def criar_familia(
    nome_responsavel: str = Form(...),
    bairro: str = Form(""),
    telefone: str = Form(""),
    num_pessoas: int = Form(1),
    criancas: int = Form(0),
    conn: sqlite3.Connection = Depends(get_db),
):
    repositorio.criar_familia(conn, nome_responsavel, bairro, telefone, num_pessoas, criancas)
    return RedirectResponse("/familias", status_code=303)


@app.get("/doacoes", response_class=HTMLResponse)
def pagina_doacoes(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    return templates.TemplateResponse(request, "doacoes.html",
        {
            **_contexto(request, conn),
            "doacoes": repositorio.listar_doacoes(conn),
            "categorias_agrupadas": repositorio.resumo_por_categoria(conn),
        },
    )


@app.post("/doacoes")
def criar_doacao(
    item: str = Form(...),
    categoria: str = Form("alimento"),
    quantidade: int = Form(1),
    doador: str = Form(""),
    conn: sqlite3.Connection = Depends(get_db),
):
    repositorio.criar_doacao(conn, item, categoria, quantidade, doador)
    return RedirectResponse("/doacoes", status_code=303)


@app.get("/atendimentos", response_class=HTMLResponse)
def pagina_atendimentos(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    return templates.TemplateResponse(
        request,
        "atendimentos.html",
        {
            **_contexto(request, conn),
            "familias": repositorio.listar_familias(conn),
            "doacoes": repositorio.listar_doacoes(conn),
            "atendimentos": repositorio.listar_atendimentos(conn),
        },
    )


@app.post("/atendimentos")
def criar_atendimento(
    familia_id: int = Form(...),
    doacao_id: int = Form(...),
    quantidade: int = Form(1),
    voluntario: str = Form(""),
    conn: sqlite3.Connection = Depends(get_db),
):
    repositorio.criar_atendimento(conn, familia_id, doacao_id, quantidade, voluntario)
    return RedirectResponse("/atendimentos", status_code=303)


@app.get("/dashboard", response_class=HTMLResponse)
def pagina_dashboard(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    return templates.TemplateResponse(request, "dashboard.html",
        {
            **_contexto(request, conn),
            "por_categoria": repositorio.resumo_por_categoria(conn),
            "familias": repositorio.listar_familias(conn),
        },
    )


@app.get("/api/indicadores")
def api_indicadores(conn: sqlite3.Connection = Depends(get_db)):
    return repositorio.indicadores(conn)


@app.get("/health")
def health():
    return {"status": "ok"}
