"""Modelos de entrada e saída da API do catálogo."""

from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from pyflix.domain.entities.tipo_midia import TipoMidia


class EpisodioCreate(BaseModel):
    """Dados necessários para incluir um episódio na criação de uma série."""

    titulo: str = Field(min_length=1, max_length=300)
    temporada: int = Field(ge=1)
    numero: int = Field(ge=1)
    duracao_minutos: int = Field(gt=0)
    classificacao_idade_minima: int


class FilmeCreate(BaseModel):
    """Dados aceitos para cadastrar um filme."""

    titulo: str = Field(min_length=1, max_length=300)
    duracao_minutos: int = Field(gt=0)
    classificacao_idade_minima: int
    avaliacao: Decimal | None = Field(default=None, ge=0, le=10, decimal_places=2)


class SerieCreate(BaseModel):
    """Dados aceitos para cadastrar uma série e seus episódios."""

    titulo: str = Field(min_length=1, max_length=300)
    classificacao_idade_minima: int
    episodios: list[EpisodioCreate] = Field(default_factory=list)


class EpisodioResponse(BaseModel):
    """Representação pública de um episódio da série."""

    model_config = ConfigDict(from_attributes=True)

    identificador: UUID
    titulo: str
    temporada: int
    numero: int
    duracao_minutos: int
    classificacao_idade_minima: int


class FilmeResponse(BaseModel):
    """Representação pública de um filme."""

    model_config = ConfigDict(from_attributes=True)

    identificador: UUID
    titulo: str
    tipo: TipoMidia
    classificacao_idade_minima: int
    duracao_minutos: int
    avaliacao: Decimal | None


class SerieResponse(BaseModel):
    """Representação pública de uma série e seus episódios."""

    model_config = ConfigDict(from_attributes=True)

    identificador: UUID
    titulo: str
    tipo: TipoMidia
    classificacao_idade_minima: int
    episodios: list[EpisodioResponse]
    duracao_total_minutos: int


CatalogoResponse = FilmeResponse | SerieResponse
