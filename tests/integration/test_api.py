"""Testes HTTP de ponta a ponta para os fluxos básicos do catálogo."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pyflix.config import Settings
from pyflix.infrastructure.database.base import Base
from pyflix.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Fornece uma API isolada ligada a um banco SQLite temporário."""
    app = create_app(Settings(database_url=f"sqlite:///{tmp_path / 'api-test.db'}"))
    Base.metadata.create_all(bind=app.state.engine)
    with TestClient(app) as test_client:
        yield test_client


def test_health_informa_que_a_api_esta_ativa(client: TestClient) -> None:
    """O endpoint de saúde responde sem depender de dados do catálogo."""
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_fluxo_de_filme_cria_lista_consulta_e_remove(client: TestClient) -> None:
    """Um filme criado fica disponível para consulta até ser removido."""
    criado = client.post(
        "/api/v1/catalogo/filmes",
        json={
            "titulo": "O Viajante",
            "duracao_minutos": 118,
            "classificacao_idade_minima": 12,
            "avaliacao": "8.25",
        },
    )

    assert criado.status_code == 201
    filme = criado.json()
    assert filme["titulo"] == "O Viajante"
    assert filme["tipo"] == "filme"
    identificador = filme["identificador"]

    listagem = client.get("/api/v1/catalogo")
    assert listagem.status_code == 200
    assert len(listagem.json()) == 1
    assert listagem.json()[0]["identificador"] == identificador

    consulta = client.get(f"/api/v1/catalogo/{identificador}")
    assert consulta.status_code == 200
    assert consulta.json()["avaliacao"] == "8.25"

    removido = client.delete(f"/api/v1/catalogo/{identificador}")
    assert removido.status_code == 204
    ausente = client.get(f"/api/v1/catalogo/{identificador}")
    assert ausente.status_code == 404


def test_criar_serie_persiste_episodios_em_ordem(client: TestClient) -> None:
    """A resposta da série inclui episódios ordenados e duração total."""
    resposta = client.post(
        "/api/v1/catalogo/series",
        json={
            "titulo": "Horizontes",
            "classificacao_idade_minima": 14,
            "episodios": [
                {
                    "titulo": "Segundo passo",
                    "temporada": 1,
                    "numero": 2,
                    "duracao_minutos": 42,
                    "classificacao_idade_minima": 12,
                },
                {
                    "titulo": "Primeiro passo",
                    "temporada": 1,
                    "numero": 1,
                    "duracao_minutos": 38,
                    "classificacao_idade_minima": 14,
                },
            ],
        },
    )

    assert resposta.status_code == 201
    serie = resposta.json()
    assert serie["tipo"] == "serie"
    assert [episodio["numero"] for episodio in serie["episodios"]] == [1, 2]
    assert serie["duracao_total_minutos"] == 80


def test_criar_serie_rejeita_episodio_com_classificacao_superior(client: TestClient) -> None:
    """A API expõe como conflito a violação de uma regra do agregado."""
    resposta = client.post(
        "/api/v1/catalogo/series",
        json={
            "titulo": "Horizontes",
            "classificacao_idade_minima": 10,
            "episodios": [
                {
                    "titulo": "Conteúdo restrito",
                    "temporada": 1,
                    "numero": 1,
                    "duracao_minutos": 38,
                    "classificacao_idade_minima": 18,
                }
            ],
        },
    )

    assert resposta.status_code == 409
    assert "classificação" in resposta.json()["detail"]


def test_criar_filme_rejeita_classificacao_fora_das_faixas(client: TestClient) -> None:
    """Dados que não correspondem às faixas aceitas viram erro de validação."""
    resposta = client.post(
        "/api/v1/catalogo/filmes",
        json={"titulo": "Inválido", "duracao_minutos": 90, "classificacao_idade_minima": 11},
    )

    assert resposta.status_code == 422
