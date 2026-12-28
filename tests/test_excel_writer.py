from pathlib import Path

from openpyxl import load_workbook

from preenchimento_planilha.excel_writer import preencher_planilha_gpon
from preenchimento_planilha.kmz_parser import ler_elementos_kmz
from preenchimento_planilha.rules import categorizar_itens


def test_preencher_planilha_dry_run_e_salvar(
    kmz_exemplo: Path, planilha_exemplo: Path
) -> None:
    elementos, _ = ler_elementos_kmz(kmz_exemplo)
    dados = categorizar_itens(elementos)

    res_dry = preencher_planilha_gpon(planilha_exemplo, dados, dry_run=True)
    assert res_dry.backup_path is None

    res_real = preencher_planilha_gpon(planilha_exemplo, dados, dry_run=False)
    assert res_real.aba == "Certificacao"
    assert res_real.backup_path is not None and res_real.backup_path.exists()

    wb = load_workbook(planilha_exemplo)
    ws = wb["Certificacao"]
    assert ws["C2"].value == "CX-01"
    assert ws["E2"].value == "SP-1/8"
    assert ws["F2"].value == "CE-01"