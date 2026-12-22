"""Value objects: valores imutáveis que protegem as invariantes do domínio."""

from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.domain.value_objects.email import Email

__all__ = ["Avaliacao", "ClassificacaoIndicativa", "Duracao", "Email"]
