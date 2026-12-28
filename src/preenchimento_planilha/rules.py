"""Regras de categorização óptica e cálculo de linhas."""

from __future__ import annotations

from dataclasses import dataclass

from .kmz_parser import ElementoKML

SPLITTERS_LINHAS: dict[str, int] = {
    "1/4": 4,
    "1/8": 8,
    "1/16": 16,
    "10/90": 2,
}


@dataclass
class DadosBlocoOptico:
    olt: str
    pon: str
    cx: list[str]
    ce: list[str]
    sp: list[str]
    ce_hub: str
    linhas_necessarias: int


def categorizar_itens(lista_itens: list[ElementoKML]) -> DadosBlocoOptico:
    """Agrupa CX, CE, SP e CE_HUB e calcula o número mínimo de linhas."""
    cxs: list[str] = []
    ces: list[str] = []
    sps: list[str] = []
    cxes: list[str] = []
    linhas_necessarias = 1

    for elem in lista_itens:
        txt = elem.item
        upper_txt = txt.upper()

        if "SP-" in upper_txt or upper_txt.startswith("SP"):
            sps.append(txt)
            for padrao, qtd in SPLITTERS_LINHAS.items():
                if padrao in upper_txt:
                    linhas_necessarias = max(linhas_necessarias, qtd)
        elif "CE-" in upper_txt or upper_txt.startswith("CE-"):
            ces.append(txt)
        elif "CXE" in upper_txt:
            cxes.append(txt)
        elif "CX-" in upper_txt or upper_txt.startswith("CX-"):
            cxs.append(txt)

    ce_hub = ces[0] if ces else ""
    linhas_necessarias = max(linhas_necessarias, len(cxs), len(cxes))

    primeiro = lista_itens[0] if lista_itens else ElementoKML("", "", "")
    return DadosBlocoOptico(
        olt=primeiro.olt,
        pon=primeiro.pon,
        cx=cxs,
        ce=ces,
        sp=sps,
        ce_hub=ce_hub,
        linhas_necessarias=linhas_necessarias,
    )
