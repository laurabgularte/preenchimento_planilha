from pathlib import Path

from preenchimento_planilha.kmz_parser import ler_elementos_kmz


def test_ler_elementos_kmz_filtra_existente_e_deduplica(kmz_exemplo: Path) -> None:
    elementos, ignorados = ler_elementos_kmz(kmz_exemplo)

    assert ignorados == 1
    assert [(e.olt, e.pon, e.item) for e in elementos] == [
        ("01", "03", "CE-01"),
        ("01", "03", "CX-01"),
        ("01", "03", "SP-1/8"),
    ]
