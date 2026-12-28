"""Interface CLI para processar KMZ e preencher a planilha de certificação GPON."""

from __future__ import annotations

import argparse
from pathlib import Path

from .excel_writer import preencher_planilha_gpon
from .kmz_parser import ler_elementos_kmz
from .rules import categorizar_itens


def resolver_caminho_kmz(nome_kmz: str, downloads_dir: Path | None = None) -> Path | None:
    """Procura o arquivo KMZ no caminho informado, pasta atual ou Downloads."""
    nome = nome_kmz.strip()
    if not nome.lower().endswith(".kmz"):
        nome = f"{nome}.kmz"

    candidatos = [
        Path(nome),
        (downloads_dir or (Path.home() / "Downloads")) / nome,
    ]
    for candidato in candidatos:
        if candidato.exists():
            return candidato
    return None


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Preenche a planilha de certificação GPON a partir de um KMZ."
    )
    parser.add_argument("--kmz", help="Nome ou caminho do arquivo .kmz.")
    parser.add_argument(
        "--excel",
        default="Planilha Certificação de Rede GPON.xlsx",
        help="Caminho da planilha .xlsx alvo.",
    )
    parser.add_argument(
        "--downloads-dir",
        type=Path,
        default=None,
        help="Pasta alternativa para buscar o KMZ (padrão: ~/Downloads).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula o preenchimento sem salvar alterações no arquivo .xlsx.",
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Desativa a criação automática de backup antes de salvar.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)

    nome_kmz = (
        args.kmz
        or input("Digite o nome do arquivo KMZ (ex: AHS - JOSE LUIS BERNARDES.kmz): ").strip()
    )
    caminho_kmz = resolver_caminho_kmz(nome_kmz, args.downloads_dir)
    if caminho_kmz is None:
        print(f"Aviso: arquivo '{nome_kmz}' não encontrado na pasta atual nem em Downloads.")
        return 1

    caminho_excel = Path(args.excel)
    if not caminho_excel.exists():
        print(f"Aviso: planilha '{caminho_excel}' não encontrada.")
        return 1

    elementos, ignorados = ler_elementos_kmz(caminho_kmz)
    if not elementos:
        print("Nenhum elemento válido encontrado no KMZ.")
        return 1

    dados = categorizar_itens(elementos)
    print(
        f"KMZ lido -> OLT: {dados.olt} | PON: {dados.pon} | "
        f"Linhas necessárias: {dados.linhas_necessarias} | Ignorados: {ignorados}"
    )

    try:
        resultado = preencher_planilha_gpon(
            caminho_excel,
            dados,
            dry_run=args.dry_run,
            criar_copia_seguranca=not args.no_backup,
        )
    except ValueError as exc:
        print(f"Aviso: {exc}")
        return 1

    modo = "DRY-RUN" if args.dry_run else "SALVO"
    print(
        f"[{modo}] Aba: '{resultado.aba}' | "
        f"Linhas atualizadas: {resultado.linhas_atualizadas} | "
        f"Backup: {resultado.backup_path or 'nenhum'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
