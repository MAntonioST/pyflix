"""Exceções específicas das regras e operações do domínio."""


class ErroDeDominio(Exception):
    """Base para erros esperados produzidos pelas regras do domínio."""


class DadoInvalidoError(ErroDeDominio):
    """Indica que um dado viola uma invariante do domínio."""


class RegraDeNegocioError(ErroDeDominio):
    """Indica uma operação proibida por uma regra de negócio."""


class TipoNaoSuportadoError(ErroDeDominio):
    """Indica que não há comportamento registrado para o tipo recebido."""


class ItemNaoEncontradoError(ErroDeDominio):
    """Indica que o item solicitado não existe."""
