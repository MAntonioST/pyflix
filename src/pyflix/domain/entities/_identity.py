"""Funções auxiliares para identidade de entidades."""

from uuid import UUID


def mesma_entidade(entidade: object, outra: object) -> bool:
    """Compara identidade apenas entre objetos do mesmo tipo concreto."""
    if type(entidade) is not type(outra):
        return False
    identificador = getattr(entidade, "_identificador", None)
    return isinstance(identificador, UUID) and identificador == getattr(outra, "_identificador", None)


def hash_entidade(entidade: object) -> int:
    """Calcula hash compatível com a identidade e o tipo concreto da entidade."""
    identificador = getattr(entidade, "_identificador", None)
    if not isinstance(identificador, UUID):
        raise TypeError("A entidade precisa possuir um identificador UUID.")
    return hash((type(entidade), identificador))
