"""Testes unitários dos objetos-valor e de suas invariantes."""

from dataclasses import FrozenInstanceError  # Exceção esperada ao alterar dataclass congelado.
from decimal import Decimal  # Cria as notas com precisão decimal explícita.

import pytest  # Framework de testes e context manager para exceções.

from pyflix.domain.exceptions import DadoInvalidoError
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.domain.value_objects.email import Email


def test_email_normaliza_espacos_e_letras_maiusculas() -> None:
    email = Email("  Marco@Example.COM  ")
    assert email.valor == "marco@example.com"
    assert str(email) == "marco@example.com"


@pytest.mark.parametrize("entrada", ["", "sem-arroba", "a@b", "a b@c.com", "@host.com"])
def test_email_rejeita_formato_invalido(entrada: str) -> None:
    with pytest.raises(DadoInvalidoError):
        Email(entrada)


def test_email_e_imutavel() -> None:
    email = Email("user@example.com")
    with pytest.raises(FrozenInstanceError):
        email.valor = "other@example.com"  # type: ignore[misc]


def test_duracao_aceita_inteiro_positivo() -> None:
    duracao = Duracao(120)
    assert duracao.minutos == 120


@pytest.mark.parametrize("entrada", [0, -1])
def test_duracao_rejeita_zero_e_negativo(entrada: int) -> None:
    with pytest.raises(DadoInvalidoError):
        Duracao(entrada)


def test_duracao_rejeita_booleano_apesar_de_bool_ser_subtipo_de_int() -> None:
    with pytest.raises(DadoInvalidoError):
        Duracao(True)  # bool é subclasse de int, então a tipagem aceita e o domínio rejeita.


def test_avaliacao_normaliza_para_decimal_e_converte_para_float_sob_demanda() -> None:
    avaliacao = Avaliacao(Decimal("8.75"))
    assert avaliacao.valor == Decimal("8.75")
    assert float(avaliacao) == 8.75


@pytest.mark.parametrize("entrada", [Decimal("-0.01"), Decimal("10.01")])
def test_avaliacao_rejeita_valores_fora_da_escala(entrada: Decimal) -> None:
    with pytest.raises(DadoInvalidoError):
        Avaliacao(entrada)


def test_avaliacao_rejeita_valor_nao_numerico() -> None:
    with pytest.raises(DadoInvalidoError):
        Avaliacao("nota")  # type: ignore[arg-type]


def test_avaliacao_rejeita_nan_e_infinito() -> None:
    with pytest.raises(DadoInvalidoError):
        Avaliacao(Decimal("NaN"))
    with pytest.raises(DadoInvalidoError):
        Avaliacao(Decimal("Infinity"))


def test_avaliacao_rejeita_mais_de_duas_casas_decimais() -> None:
    with pytest.raises(DadoInvalidoError):
        Avaliacao(Decimal("9.999"))


def test_classificacao_indicativa_aceita_faixa_e_compara_com_limite() -> None:
    classificacao = ClassificacaoIndicativa(FaixaEtaria.DEZ)
    assert classificacao.permite_idade_maxima(FaixaEtaria.DEZ)
    assert not classificacao.permite_idade_maxima(FaixaEtaria.LIVRE)


def test_classificacao_indicativa_rejeita_faixa_que_nao_seja_enum() -> None:
    with pytest.raises(DadoInvalidoError):
        ClassificacaoIndicativa(11)  # type: ignore[arg-type]
