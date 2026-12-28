"""Extração de elementos ópticos a partir de arquivos KMZ/KML."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

KML_NS = {"kml": "http://www.opengis.net/kml/2.2"}


@dataclass(frozen=True)
class ElementoKML:
    olt: str
    pon: str
    item: str


def _extrair_olt_pon(nome_folder: str, olt_atual: str, pon_atual: str) -> tuple[str, str]:
    upper_folder = nome_folder.upper()
    if "OLT" not in upper_folder or "PON" not in upper_folder:
        return olt_atual, pon_atual

    nova_olt = olt_atual
    nova_pon = pon_atual

    match_olt = re.search(r"\bOLT[-_\s:]*([A-Z0-9]+)\b", upper_folder)
    if match_olt:
        nova_olt = match_olt.group(1).strip()

    match_pon = re.search(r"\bPON[-_\s:]*([A-Z0-9]+)\b", upper_folder)
    if match_pon:
        nova_pon = match_pon.group(1).strip()

    return nova_olt, nova_pon


def _iter_folders(elemento: ET.Element, ns: dict[str, str]) -> list[ET.Element]:
    folders = elemento.findall("kml:Folder", ns)
    if folders:
        return folders
    folders = elemento.findall("Folder")
    if folders:
        return folders
    doc = elemento.find("kml:Document", ns)
    if doc is None:
        doc = elemento.find("Document")
    if doc is not None:
        return doc.findall("kml:Folder", ns) or doc.findall("Folder")
    return []


def _iter_placemarks(elemento: ET.Element, ns: dict[str, str]) -> list[ET.Element]:
    placemarks = elemento.findall("kml:Placemark", ns)
    if placemarks:
        return placemarks
    return elemento.findall("Placemark")


def _find_name(elemento: ET.Element, ns: dict[str, str]) -> str:
    nome = elemento.find("kml:name", ns)
    if nome is None:
        nome = elemento.find("name")
    return (nome.text or "").strip() if nome is not None else ""


def parse_kml_elementos(
    kml_content: bytes | str,
    *,
    excluir_existente_no_fim: bool = True,
) -> tuple[list[ElementoKML], int]:
    """Extrai elementos de um KML e retorna (elementos_validos, total_ignorados)."""
    root = ET.fromstring(kml_content)
    elementos: list[ElementoKML] = []
    ignorados = 0
    vistos: set[tuple[str, str, str]] = set()

    def varrer(elemento: ET.Element, olt_atual: str = "", pon_atual: str = "") -> None:
        nonlocal ignorados
        for folder in _iter_folders(elemento, KML_NS):
            nome_folder = _find_name(folder, KML_NS)
            prox_olt, prox_pon = _extrair_olt_pon(nome_folder, olt_atual, pon_atual)

            for placemark in _iter_placemarks(folder, KML_NS):
                nome_item = _find_name(placemark, KML_NS)
                if not nome_item:
                    continue
                upper_item = nome_item.upper()
                if excluir_existente_no_fim and upper_item.endswith("EXISTENTE"):
                    ignorados += 1
                    continue

                chave = (prox_olt, prox_pon, nome_item)
                if chave not in vistos:
                    vistos.add(chave)
                    elementos.append(ElementoKML(olt=prox_olt, pon=prox_pon, item=nome_item))

            varrer(folder, prox_olt, prox_pon)

    varrer(root)
    return elementos, ignorados


def ler_elementos_kmz(
    caminho_kmz: Path,
    *,
    excluir_existente_no_fim: bool = True,
) -> tuple[list[ElementoKML], int]:
    """Lê todos os arquivos .kml dentro de um .kmz."""
    elementos: list[ElementoKML] = []
    total_ignorados = 0

    with zipfile.ZipFile(caminho_kmz, "r") as kmz:
        for nome_arquivo in kmz.namelist():
            if nome_arquivo.lower().endswith(".kml"):
                conteudo = kmz.read(nome_arquivo)
                parciais, ignorados = parse_kml_elementos(
                    conteudo,
                    excluir_existente_no_fim=excluir_existente_no_fim,
                )
                elementos.extend(parciais)
                total_ignorados += ignorados

    return elementos, total_ignorados
