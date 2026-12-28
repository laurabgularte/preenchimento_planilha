from preenchimento_planilha.kmz_parser import ElementoKML
from preenchimento_planilha.rules import categorizar_itens


def test_categorizar_itens_splitter_1_8() -> None:
    itens = [
        ElementoKML("01", "03", "CE-01"),
        ElementoKML("01", "03", "CX-01"),
        ElementoKML("01", "03", "SP-1/8"),
    ]

    dados = categorizar_itens(itens)

    assert dados.olt == "01"
    assert dados.pon == "03"
    assert dados.ce_hub == "CE-01"
    assert dados.linhas_necessarias == 8
