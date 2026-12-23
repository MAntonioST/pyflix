"""Testes de integração do mapeamento ORM de mídias."""

from decimal import Decimal  # Usado para testar que a nota preserva precisão decimal.
from uuid import uuid4  # Gera identificadores únicos para os registros do teste.

from sqlalchemy.orm import Session  # Abre uma unidade de trabalho contra o banco de teste.

from pyflix.infrastructure.database.base import Base  # Metadados usados para criar as tabelas.
from pyflix.infrastructure.database.models import MidiaModel  # Modelo persistente que será testado.
from pyflix.infrastructure.database.session import create_database_engine  # Fábrica já validada de engines.


def test_persiste_filme_serie_e_episodios() -> None:
    """Confirma persistência, relacionamento e ordenação dos episódios de uma série."""
    engine = create_database_engine("sqlite:///:memory:")  # Banco isolado, descartado ao final do teste.
    Base.metadata.create_all(engine)  # Cria as tabelas registradas nos metadados.

    identificador_serie = uuid4()  # Mantém o UUID para buscar a série após recarregar os dados.
    identificador_filme = uuid4()  # Mantém o UUID para buscar o filme após recarregar os dados.

    serie = MidiaModel(  # Cria a linha que representa a série.
        id=identificador_serie,
        titulo="Série de teste",
        tipo="serie",
        classificacao=12,
    )
    episodio_dois = MidiaModel(  # Adiciona primeiro o episódio dois para testar a ordenação.
        id=uuid4(),
        titulo="Segundo episódio",
        tipo="episodio",
        classificacao=10,
        duracao_minutos=42,
        temporada=1,
        numero_episodio=2,
        serie=serie,
    )
    episodio_um = MidiaModel(  # Adiciona depois o episódio um, que deve ser listado primeiro.
        id=uuid4(),
        titulo="Primeiro episódio",
        tipo="episodio",
        classificacao=10,
        duracao_minutos=40,
        temporada=1,
        numero_episodio=1,
        serie=serie,
    )
    filme = MidiaModel(  # Cria um filme com duração e avaliação decimal.
        id=identificador_filme,
        titulo="Filme de teste",
        tipo="filme",
        classificacao=10,
        duracao_minutos=120,
        avaliacao=Decimal("8.75"),
    )

    try:  # Garante que o engine seja liberado mesmo se alguma asserção falhar.
        with Session(engine) as session:  # O contexto fecha a sessão ao terminar.
            session.add_all([serie, episodio_dois, episodio_um, filme])  # Agenda todos os registros.
            session.commit()  # Persiste os registros e seus relacionamentos.

            session.expire_all()  # Força a próxima leitura a buscar os dados persistidos.
            serie_recuperada = session.get(MidiaModel, identificador_serie)  # Recarrega a série.
            filme_recuperado = session.get(MidiaModel, identificador_filme)  # Recarrega o filme.

            assert serie_recuperada is not None  # Confirma que a série foi persistida.
            assert [  # Confirma que episódios são carregados em ordem de temporada e número.
                episodio.numero_episodio for episodio in serie_recuperada.episodios
            ] == [1, 2]

            assert filme_recuperado is not None  # Confirma que o filme foi persistido.
            assert filme_recuperado.avaliacao == Decimal("8.75")  # Confere a nota sem perda de precisão.
    finally:
        engine.dispose()  # Fecha as conexões e libera os recursos do banco em memória.
