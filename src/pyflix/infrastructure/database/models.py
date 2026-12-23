"""Modelo relacional de mídia usado somente pela camada de infraestrutura."""

from __future__ import annotations  # Permite referenciar esta classe nas anotações de relacionamento.

from decimal import Decimal  # Representa a avaliação sem imprecisão binária.
from uuid import UUID  # Mantém os identificadores compatíveis com o domínio.

from sqlalchemy import (  # Importa tipos, restrições e recursos de relacionamento do SQLAlchemy.
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship  # API tipada do SQLAlchemy 2.x.
from sqlalchemy.types import Uuid  # Armazena UUIDs de forma compatível com SQLite e outros bancos.

from pyflix.infrastructure.database.base import Base  # A base registra este modelo nos metadados do banco.


class MidiaModel(Base):  # Registro ORM independente das entidades puras do domínio.
    """Representação persistente de filme, série ou episódio."""

    __tablename__ = "midias"  # Todas as mídias ficam na mesma tabela, diferenciadas pelo tipo.

    __table_args__ = (  # Restrições protegem invariantes básicas mesmo fora da aplicação.
        CheckConstraint(  # Restringe os tipos persistidos aos três suportados pelo domínio.
            "tipo IN ('filme', 'serie', 'episodio')",
            name="ck_midias_tipo_valido",
        ),
        CheckConstraint(  # Limita classificação aos valores válidos do enum FaixaEtaria.
            "classificacao IN (0, 10, 12, 14, 16, 18)",
            name="ck_midias_classificacao_valida",
        ),
        CheckConstraint(  # Durações ausentes são permitidas; presentes devem ser positivas.
            "duracao_minutos IS NULL OR duracao_minutos > 0",
            name="ck_midias_duracao_positiva",
        ),
        CheckConstraint(  # Avaliações podem ser omitidas, mas precisam respeitar a escala de 0 a 10.
            "avaliacao IS NULL OR (avaliacao >= 0 AND avaliacao <= 10)",
            name="ck_midias_avaliacao_valida",
        ),
        CheckConstraint(  # Garante que cada tipo de mídia tenha apenas os campos que lhe pertencem.
            """
            (tipo = 'filme'
                AND duracao_minutos IS NOT NULL
                AND temporada IS NULL
                AND numero_episodio IS NULL
                AND serie_id IS NULL)
            OR
            (tipo = 'serie'
                AND duracao_minutos IS NULL
                AND avaliacao IS NULL
                AND temporada IS NULL
                AND numero_episodio IS NULL
                AND serie_id IS NULL)
            OR
            (tipo = 'episodio'
                AND duracao_minutos IS NOT NULL
                AND avaliacao IS NULL
                AND temporada > 0
                AND numero_episodio > 0
                AND serie_id IS NOT NULL)
            """,
            name="ck_midias_campos_por_tipo",
        ),
        UniqueConstraint(  # Impede repetir número de episódio na mesma temporada e série.
            "serie_id",
            "temporada",
            "numero_episodio",
            name="uq_episodio_serie_temporada_numero",
        ),
    )

    id: Mapped[UUID] = mapped_column(  # UUID preserva a identidade criada pelo domínio.
        Uuid(as_uuid=True),
        primary_key=True,
    )
    titulo: Mapped[str] = mapped_column(  # O título é texto obrigatório no catálogo.
        String(300),
        nullable=False,
    )
    tipo: Mapped[str] = mapped_column(  # Discriminador textual: filme, serie ou episodio.
        String(20),
        nullable=False,
    )
    classificacao: Mapped[int] = mapped_column(  # Guarda o valor inteiro de FaixaEtaria.
        SmallInteger,
        nullable=False,
    )
    duracao_minutos: Mapped[int | None] = mapped_column(  # Só filme e episódio têm duração própria.
        Integer,
        nullable=True,
    )
    avaliacao: Mapped[Decimal | None] = mapped_column(  # A nota de filme é opcional e decimal.
        Numeric(4, 2),
        nullable=True,
    )
    temporada: Mapped[int | None] = mapped_column(  # Só episódios informam a temporada.
        Integer,
        nullable=True,
    )
    numero_episodio: Mapped[int | None] = mapped_column(  # Só episódios informam seu número.
        Integer,
        nullable=True,
    )
    serie_id: Mapped[UUID | None] = mapped_column(  # Liga episódio à série que o contém.
        Uuid(as_uuid=True),
        ForeignKey("midias.id", ondelete="CASCADE"),
        nullable=True,
    )

    episodios: Mapped[list[MidiaModel]] = relationship(  # Série expõe seus episódios pelo relacionamento.
        back_populates="serie",
        cascade="all, delete-orphan",
        foreign_keys=lambda: [MidiaModel.serie_id],
        order_by=lambda: (MidiaModel.temporada, MidiaModel.numero_episodio),
    )
    serie: Mapped[MidiaModel | None] = relationship(  # Episódio aponta de volta para sua série.
        back_populates="episodios",
        foreign_keys=lambda: [MidiaModel.serie_id],
        remote_side=lambda: [MidiaModel.id],
    )
