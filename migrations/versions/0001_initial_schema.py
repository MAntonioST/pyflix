"""Cria as tabelas iniciais de filmes, séries e episódios."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Cria o esquema relacional inicial do catálogo."""
    op.create_table(
        "filmes",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("titulo", sa.String(length=300), nullable=False),
        sa.Column("classificacao", sa.SmallInteger(), nullable=False),
        sa.Column("duracao_minutos", sa.Integer(), nullable=False),
        sa.Column("avaliacao", sa.Numeric(precision=4, scale=2), nullable=True),
        sa.CheckConstraint(
            "classificacao IN (0, 10, 12, 14, 16, 18)",
            name="ck_filmes_classificacao_valida",
        ),
        sa.CheckConstraint("duracao_minutos > 0", name="ck_filmes_duracao_positiva"),
        sa.CheckConstraint(
            "avaliacao IS NULL OR (avaliacao >= 0 AND avaliacao <= 10)",
            name="ck_filmes_avaliacao_valida",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "series",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("titulo", sa.String(length=300), nullable=False),
        sa.Column("classificacao", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint(
            "classificacao IN (0, 10, 12, 14, 16, 18)",
            name="ck_series_classificacao_valida",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "episodios",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("serie_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("titulo", sa.String(length=300), nullable=False),
        sa.Column("temporada", sa.Integer(), nullable=False),
        sa.Column("numero", sa.Integer(), nullable=False),
        sa.Column("duracao_minutos", sa.Integer(), nullable=False),
        sa.Column("classificacao", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint(
            "classificacao IN (0, 10, 12, 14, 16, 18)",
            name="ck_episodios_classificacao_valida",
        ),
        sa.CheckConstraint("duracao_minutos > 0", name="ck_episodios_duracao_positiva"),
        sa.CheckConstraint("temporada > 0", name="ck_episodios_temporada_positiva"),
        sa.CheckConstraint("numero > 0", name="ck_episodios_numero_positivo"),
        sa.ForeignKeyConstraint(["serie_id"], ["series.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "serie_id",
            "temporada",
            "numero",
            name="uq_episodio_serie_temporada_numero",
        ),
    )


def downgrade() -> None:
    """Remove as tabelas na ordem inversa das dependências."""
    op.drop_table("episodios")
    op.drop_table("series")
    op.drop_table("filmes")
