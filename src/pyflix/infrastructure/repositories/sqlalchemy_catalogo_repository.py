"""Repositório SQLAlchemy para as raízes persistentes do catálogo."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.infrastructure.database.data_mappers import RegistroDeDataMappers
from pyflix.infrastructure.database.models import EpisodioModel, FilmeModel, SerieModel


class SqlAlchemyCatalogoRepository:
    """Implementa a porta de catálogo usando uma sessão SQLAlchemy ativa."""

    def __init__(self, session: Session, mappers: RegistroDeDataMappers | None = None) -> None:
        self._session = session
        self._mappers = mappers if mappers is not None else RegistroDeDataMappers()

    def buscar_por_id(self, identificador: UUID) -> ItemCatalogo | None:
        """Busca primeiro um filme e depois uma série pela identidade."""
        filme = self._session.get(FilmeModel, identificador)
        if filme is not None:
            return self._mappers.para_entidade(filme)
        consulta_serie = (
            select(SerieModel)
            .options(selectinload(SerieModel.episodios))
            .where(SerieModel.id == identificador)
        )
        serie = self._session.scalar(consulta_serie)
        return self._mappers.para_entidade(serie) if serie is not None else None

    def listar(self) -> list[ItemCatalogo]:
        """Lista filmes e séries, carregando os episódios de cada agregado."""
        filmes = self._session.scalars(select(FilmeModel).order_by(FilmeModel.id)).all()
        consulta_series = (
            select(SerieModel).options(selectinload(SerieModel.episodios)).order_by(SerieModel.id)
        )
        series = self._session.scalars(consulta_series).all()
        itens: list[ItemCatalogo] = [self._mappers.para_entidade(filme) for filme in filmes]
        itens.extend(self._mappers.para_entidade(serie) for serie in series)
        return itens

    def salvar(self, item: ItemCatalogo) -> None:
        """Insere ou atualiza uma raiz e seu agregado relacionado."""
        modelo = self._mappers.para_modelo(item)
        if type(modelo) is not SerieModel:
            self._session.merge(modelo)
            return
        consulta_serie = (
            select(SerieModel).options(selectinload(SerieModel.episodios)).where(SerieModel.id == modelo.id)
        )
        serie_existente = self._session.scalar(consulta_serie)
        if serie_existente is None:
            self._session.add(modelo)
            return
        serie_existente.episodios.clear()
        self._session.flush()
        serie_existente.titulo = modelo.titulo
        serie_existente.classificacao = modelo.classificacao
        serie_existente.episodios = [
            EpisodioModel(
                id=episodio.id,
                titulo=episodio.titulo,
                temporada=episodio.temporada,
                numero=episodio.numero,
                duracao_minutos=episodio.duracao_minutos,
                classificacao=episodio.classificacao,
            )
            for episodio in modelo.episodios
        ]

    def remover(self, identificador: UUID) -> bool:
        """Remove a raiz encontrada e seus episódios em cascata."""
        item = self.buscar_por_id(identificador)
        if item is None:
            return False
        modelo = self._mappers.para_modelo(item)
        modelo_persistido = self._session.get(type(modelo), identificador)
        if modelo_persistido is None:
            return False
        self._session.delete(modelo_persistido)
        return True
