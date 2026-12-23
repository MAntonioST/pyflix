"""Funções auxiliares para validar dados comuns das entidades."""

from pyflix.domain.exceptions import DadoInvalidoError


def normalizar_titulo(titulo: str, mensagem_erro: str) -> str:
    """Remove espaços externos do título e rejeita valores vazios."""
    titulo_normalizado = titulo.strip()
    if not titulo_normalizado:
        raise DadoInvalidoError(mensagem_erro)
    return titulo_normalizado
