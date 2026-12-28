"""Mapeamento de colunas, backup e preenchimento da planilha GPON."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet

from .rules import DadosBlocoOptico


@dataclass
class ResultadoPreenchimento:
    aba: str
    linhas_atualizadas: int
    backup_path: Path | None


def _texto_celula(ws: Worksheet, row: int, col: int) -> str:
    valor = ws.cell(row=row, column=col).value
    return "" if valor is None else str(valor).strip()


def mapear_colunas_excel(ws: Worksheet) -> tuple[dict[str, int], int]:
    """Localiza colunas CX, CE, SP, CE_HUB, OLT e PON acumulando todas as linhas do topo."""
    mapeamento: dict[str, int] = {}
    linha_cabecalho = 3
    max_col = ws.max_column

    for r in range(1, min(ws.max_row, 6) + 1):
        achou_na_linha = False
        for c in range(1, max_col + 1):
            val = _texto_celula(ws, r, c).upper()
            if not val:
                continue
            if "CX" in val and ("NVO" in val or "NOVO" in val):
                mapeamento.setdefault("CX", c)
                achou_na_linha = True
            elif "CE" in val and ("NVO" in val or "NOVO" in val) and "HUB" not in val:
                mapeamento.setdefault("CE", c)
                achou_na_linha = True
            elif "SP" in val and "HUB" in val:
                mapeamento.setdefault("SP", c)
                achou_na_linha = True
            elif "CE" in val and "HUB" in val:
                mapeamento.setdefault("CE_HUB", c)
                achou_na_linha = True
            elif val == "OLT":
                mapeamento.setdefault("OLT", c)
                achou_na_linha = True
            elif "PON" in val:
                mapeamento.setdefault("PON", c)
                achou_na_linha = True
        if achou_na_linha and len(mapeamento) >= 4:
            linha_cabecalho = r

    return mapeamento, linha_cabecalho


def criar_backup(caminho_excel: Path, pasta_backup: Path | None = None) -> Path:
    """Cria uma cópia de segurança com timestamp antes de salvar."""
    destino_dir = pasta_backup or (caminho_excel.parent / "backups")
    destino_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = destino_dir / f"{caminho_excel.stem}_{timestamp}{caminho_excel.suffix}"
    shutil.copy2(caminho_excel, backup)
    return backup


def preencher_planilha_gpon(
    caminho_excel: Path,
    dados: DadosBlocoOptico,
    *,
    dry_run: bool = False,
    criar_copia_seguranca: bool = True,
) -> ResultadoPreenchimento:
    """Preenche a aba correspondente a (OLT, PON) com opção de simulação."""
    wb = load_workbook(caminho_excel)

    aba_encontrada: str | None = None
    linhas_alvo: list[int] = []
    cols: dict[str, int] = {}

    for nome_aba in wb.sheetnames:
        ws = wb[nome_aba]
        mapeamento, l_cab = mapear_colunas_excel(ws)
        if "OLT" not in mapeamento or "PON" not in mapeamento:
            continue

        candidatas = [
            row
            for row in range(l_cab + 1, ws.max_row + 1)
            if _texto_celula(ws, row, mapeamento["OLT"]) == dados.olt
            and _texto_celula(ws, row, mapeamento["PON"]) == dados.pon
        ]
        if candidatas:
            aba_encontrada = nome_aba
            linhas_alvo = candidatas
            cols = mapeamento
            break

    if aba_encontrada is None:
        raise ValueError(
            f"Bloco OLT '{dados.olt}' / PON '{dados.pon}' não encontrado em nenhuma aba."
        )

    ws = wb[aba_encontrada]
    atualizadas = 0

    for idx, row in enumerate(linhas_alvo):
        if idx >= dados.linhas_necessarias:
            break
        if idx < len(dados.cx) and "CX" in cols:
            ws.cell(row=row, column=cols["CX"], value=dados.cx[idx])
        if idx < len(dados.ce) and "CE" in cols:
            ws.cell(row=row, column=cols["CE"], value=dados.ce[idx])
        if "SP" in cols and dados.sp:
            ws.cell(row=row, column=cols["SP"], value=" / ".join(dados.sp))
        if "CE_HUB" in cols and dados.ce_hub:
            ws.cell(row=row, column=cols["CE_HUB"], value=dados.ce_hub)
        atualizadas += 1

    backup_path: Path | None = None
    if not dry_run:
        if criar_copia_seguranca:
            backup_path = criar_backup(caminho_excel)
        wb.save(caminho_excel)

    return ResultadoPreenchimento(
        aba=aba_encontrada,
        linhas_atualizadas=atualizadas,
        backup_path=backup_path,
    )
