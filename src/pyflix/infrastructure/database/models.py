"""Modelos relacionais do catálogo, isolados do domínio."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Numeric, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from pyflix.infrastructure.database.base import Base


class FilmeModel(Base):
    """Registro ORM de um filme do catálogo."""

    __tablename__ = "filmes"
    __table_args__ = (
        CheckConstraint("classificacao IN (0, 10, 12, 14, 16, 18)", name="ck_filmes_classificacao_valida"),
        CheckConstraint("duracao_minutos > 0", name="ck_filmes_duracao_positiva"),
        CheckConstraint(
            "avaliacao IS NULL OR (avaliacao >= 0 AND avaliacao <= 10)",
            name="ck_filmes_avaliacao_valida",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    classificacao: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    duracao_minutos: Mapped[int] = mapped_column(Integer, nullable=False)
    avaliacao: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)


class SerieModel(Base):
    """Registro ORM de uma série e raiz do relacionamento com episódios."""

    __tablename__ = "series"
    __table_args__ = (
        CheckConstraint("classificacao IN (0, 10, 12, 14, 16, 18)", name="ck_series_classificacao_valida"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    classificacao: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    episodios: Mapped[list[EpisodioModel]] = relationship(
        back_populates="serie",
        cascade="all, delete-orphan",
        order_by=lambda: (EpisodioModel.temporada, EpisodioModel.numero),
    )


class EpisodioModel(Base):
    """Registro ORM de um episódio pertencente a uma série."""

    __tablename__ = "episodios"
    __table_args__ = (
        CheckConstraint("classificacao IN (0, 10, 12, 14, 16, 18)", name="ck_episodios_classificacao_valida"),
        CheckConstraint("duracao_minutos > 0", name="ck_episodios_duracao_positiva"),
        CheckConstraint("temporada > 0", name="ck_episodios_temporada_positiva"),
        CheckConstraint("numero > 0", name="ck_episodios_numero_positivo"),
        UniqueConstraint("serie_id", "temporada", "numero", name="uq_episodio_serie_temporada_numero"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    serie_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("series.id", ondelete="CASCADE"),
        nullable=False,
    )
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    temporada: Mapped[int] = mapped_column(Integer, nullable=False)
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    duracao_minutos: Mapped[int] = mapped_column(Integer, nullable=False)
    classificacao: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    serie: Mapped[SerieModel] = relationship(back_populates="episodios")


ModeloCatalogo = FilmeModel | SerieModel
