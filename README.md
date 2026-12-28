**Preenchimento de planilha de certificação de rede**

Automação em Python para ler arquivos `.kmz` (OLT, PON e elementos ópticos), aplicar regras de filtragem/categorização e preencher planilhas de certificação GPON em `.xlsx` com backup automático e modo `--dry-run`.

## Estrutura

- `src/preenchimento_planilha/kmz_parser.py`: leitura do `.kmz` e extração de pastas/placemarks KML.
- `src/preenchimento_planilha/rules.py`: filtro de itens `EXISTENTE`, agrupamento por `(OLT, PON)` e cálculo de linhas necessárias.
- `src/preenchimento_planilha/excel_writer.py`: mapeamento de colunas, backup e preenchimento da planilha.
- `src/preenchimento_planilha/cli.py`: interface de linha de comando.
- `tests/`: suíte de testes unitários com `pytest`.

## Instalação e uso

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
preencher-planilha --kmz "IBR - Laura Gularte.kmz" --excel "Planilha Certificação de Rede GPON.xlsx" --dry-run
