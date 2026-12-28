from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
from openpyxl import Workbook


@pytest.fixture
def kmz_exemplo(tmp_path: Path) -> Path:
    kml = """<?xml version="1.0" encoding="UTF-8"?>
    <kml xmlns="http://www.opengis.net/kml/2.2">
      <Document>
        <Folder>
          <name>OLT-01 PON 03</name>
          <Placemark><name>CE-01</name></Placemark>
          <Placemark><name>CX-01</name></Placemark>
          <Placemark><name>SP-1/8</name></Placemark>
          <Placemark><name>CX-ANTIGA EXISTENTE</name></Placemark>
        </Folder>
      </Document>
    </kml>
    """
    caminho = tmp_path / "rede_teste.kmz"
    with zipfile.ZipFile(caminho, "w") as zf:
        zf.writestr("doc.kml", kml.encode("utf-8"))
    return caminho


@pytest.fixture
def planilha_exemplo(tmp_path: Path) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Certificacao"
    ws.append(["OLT", "PON", "CX NVO", "CE NVO", "SP HUB", "CE HUB"])
    for _ in range(8):
        ws.append(["01", "03", None, None, None, None])

    caminho = tmp_path / "planilha_teste.xlsx"
    wb.save(caminho)
    return caminho
