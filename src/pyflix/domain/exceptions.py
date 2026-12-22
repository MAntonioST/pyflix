"""Exceções expressivas do domínio, sem acoplamento a protocolos externos."""


class ErroDeDominio(Exception):
    """Base comum para erros esperados produzidos por regras de negócio."""


class ValorInvalidoError(ErroDeDominio, ValueError):
    """Sinaliza que um valor fornecido não satisfaz as invariantes do domínio."""


class RegraDeNegocioError(ErroDeDominio):
    """Sinaliza uma operação válida sintaticamente, mas proibida pelo negócio."""
