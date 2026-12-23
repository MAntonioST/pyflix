"""Base declarativa compartilhada pelos modelos ORM da infraestrutura."""

from sqlalchemy.orm import DeclarativeBase  # Base do mapeamento declarativo do SQLAlchemy 2.x.


class Base(DeclarativeBase):  # Modelos ORM herdarão desta base para serem registrados nos metadados.
    """Base comum para mapear tabelas sem levar SQLAlchemy para o domínio."""

    pass  # A classe não precisa de comportamento adicional neste momento.
