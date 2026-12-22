"""Testes unitários dos objetos-valor e de suas invariantes."""

from dataclasses import FrozenInstanceError  # Exceção esperada ao alterar dataclass congelado.
from decimal import Decimal  # Cria as notas com precisão decimal explícita.

import pytest  # Framework de testes e context manager para exceções.

from pyflix.domain.exceptions import ValorInvalidoError  # Erro esperado para valor inválido.
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.domain.value_objects.email import Email


def test_email_normaliza_espacos_e_letras_maiusculas() -> None:
    # Arrange: prepara entrada com espaços e capitalização irregular.
    email = Email("  Marco@Example.COM  ")
    # Assert: o value object armazena somente a forma canônica.
    assert email.valor == "marco@example.com"
    # Assert: __str__ oferece uma apresentação amigável sem formato de debug.
    assert str(email) == "marco@example.com"


@pytest.mark.parametrize("entrada", ["", "sem-arroba", "a@b", "a b@c.com", "@host.com"])
def test_email_rejeita_formato_invalido(entrada: str) -> None:
    # Assert: todas as entradas que violam o formato básico são rejeitadas.
    with pytest.raises(ValorInvalidoError):
        # Act: construir o objeto executa sua validação automática.
        Email(entrada)


def test_email_e_imutavel() -> None:
    # Arrange: cria um valor válido antes de tentar alterá-lo.
    email = Email("user@example.com")
    # Assert: frozen=True bloqueia reatribuição após a construção.
    with pytest.raises(FrozenInstanceError):
        # Act: a atribuição deve falhar sem mudar o valor.
        email.valor = "other@example.com"  # type: ignore[misc]


def test_duracao_aceita_inteiro_positivo() -> None:
    # Arrange: cria duração válida.
    duracao = Duracao(120)
    # Assert: valor é mantido exatamente na unidade documentada (minutos).
    assert duracao.minutos == 120


@pytest.mark.parametrize("entrada", [0, -1])
def test_duracao_rejeita_zero_e_negativo(entrada: int) -> None:
    # Assert: duração de conteúdo deve ser estritamente positiva.
    with pytest.raises(ValorInvalidoError):
        # Act: construção inválida deve interromper com erro de domínio.
        Duracao(entrada)


def test_duracao_rejeita_booleano_apesar_de_bool_ser_subtipo_de_int() -> None:
    # Assert: True não pode ser interpretado silenciosamente como um minuto.
    with pytest.raises(ValorInvalidoError):
        # Act: a validação especial de bool protege a unidade do valor.
        Duracao(True)  # bool é subclasse de int, então a tipagem aceita e o domínio rejeita.


def test_avaliacao_normaliza_para_decimal_e_converte_para_float_sob_demanda() -> None:
    # Arrange: cria valor Decimal para evitar erro binário de ponto flutuante.
    avaliacao = Avaliacao(Decimal("8.75"))
    # Assert: representação canônica e conversão explícita estão disponíveis.
    assert avaliacao.valor == Decimal("8.75")
    assert float(avaliacao) == 8.75


@pytest.mark.parametrize("entrada", [Decimal("-0.01"), Decimal("10.01")])
def test_avaliacao_rejeita_valores_fora_da_escala(entrada: Decimal) -> None:
    # Assert: a escala inclui 0 e 10, mas não aceita valores fora dos limites.
    with pytest.raises(ValorInvalidoError):
        # Act: tenta construir uma nota fora do intervalo.
        Avaliacao(entrada)


def test_avaliacao_rejeita_valor_nao_numerico() -> None:
    # Assert: entrada conversível inválida vira uma exceção de domínio clara.
    with pytest.raises(ValorInvalidoError):
        # Act: string que não representa número decimal válido.
        Avaliacao("nota")  # type: ignore[arg-type]


def test_avaliacao_rejeita_nan_e_infinito() -> None:
    # Assert: valores não finitos não são avaliações válidas.
    with pytest.raises(ValorInvalidoError):
        # Act: NaN é aceito por Decimal, mas bloqueado pela regra de domínio.
        Avaliacao(Decimal("NaN"))
    # Assert: infinito também é rejeitado pela mesma invariante.
    with pytest.raises(ValorInvalidoError):
        # Act: tenta representar nota positiva infinita.
        Avaliacao(Decimal("Infinity"))


def test_avaliacao_rejeita_mais_de_duas_casas_decimais() -> None:
    # Assert: a escala permitida tem no máximo duas casas decimais.
    with pytest.raises(ValorInvalidoError):
        # Act: cria valor com precisão excedente.
        Avaliacao(Decimal("9.999"))


def test_classificacao_indicativa_aceita_faixa_e_compara_com_limite() -> None:
    # Arrange: instância válida com faixa etária de 10 anos.
    classificacao = ClassificacaoIndicativa(FaixaEtaria.DEZ)
    # Assert: conteúdo 10+ cabe em limite 10+.
    assert classificacao.permite_idade_maxima(FaixaEtaria.DEZ)
    # Assert: conteúdo 10+ não cabe em perfil com limite livre.
    assert not classificacao.permite_idade_maxima(FaixaEtaria.LIVRE)


def test_classificacao_indicativa_rejeita_faixa_que_nao_seja_enum() -> None:
    # Assert: números arbitrários não devem ser aceitos como categorias oficiais.
    with pytest.raises(ValorInvalidoError):
        # Act: enum explícito mantém conjunto permitido e ordenável.
        ClassificacaoIndicativa(11)  # type: ignore[arg-type]
