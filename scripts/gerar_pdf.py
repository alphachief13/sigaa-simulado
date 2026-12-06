"""Gera docs/entrega/documento_de_requisitos.pdf a partir de docs/requisitos.md.

Requer ``pip install markdown`` e o Google Chrome. Uso: python scripts/gerar_pdf.py
"""

import subprocess
import tempfile
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent.parent / "docs"
# Credenciais de teste: entram só no PDF e ficam fora do Git.
ACESSO = DOCS / "acesso_teste.md"
SAIDA = DOCS / "entrega" / "documento_de_requisitos.pdf"

CSS = """
@page { size: A4; margin: 18mm; }
@page larga { size: A4 landscape; margin: 14mm; }
body { font: 10.5pt/1.45 Arial, sans-serif; color: #1c2733; }
h1, h2, h3 { color: #17508f; break-after: avoid; }
h2 { margin: 22px 0 8px; border-bottom: 1px solid #c3ccd8; }
h3 { margin: 16px 0 6px; }
table { width: 100%; margin: 6px 0 14px; border-collapse: collapse; font-size: 9.5pt; }
tr, pre, img { break-inside: avoid; }
th, td { padding: 4px 6px; border: 1px solid #c3ccd8; text-align: left; vertical-align: top; }
th { background: #eaf1f9; }
code, pre { font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; }
pre { padding: 8px; border: 1px solid #c3ccd8; line-height: 1.25; }
img { display: block; max-width: 100%; max-height: 105mm; margin: 8px auto; }
img[src*=tela] { max-height: 58mm; border: 1px solid #c3ccd8; }
a { color: #17508f; }
p:has(> strong:only-child) { break-after: avoid; }
.larga { page: larga; break-before: page; break-after: page; }
.larga table { font-size: 8.8pt; }
.capa { display: flex; flex-direction: column; justify-content: space-between; height: 255mm;
  text-align: center; break-after: page; }
.capa h1 { font-size: 25pt; margin: 0 0 10px; }
"""

CAPA = """<section class="capa">
<p>UNIVERSIDADE FEDERAL DO RIO GRANDE DO NORTE<br>DEPARTAMENTO DE ENGENHARIA DE COMUNICAÇÕES<br>
DISCIPLINA PROGRAMAÇÃO AVANÇADA</p>
<div><h1>SIGAA Simulado</h1><p>Projeto III Unidade<br><b>Documento de requisitos</b></p></div>
<p><b>Aluno:</b> Victor Manuel Valentim Cordeiro<br>
<b>Professor:</b> Dr. Hertz Wilton de Castro Lins<br>Natal/RN, dezembro de 2026</p>
</section>"""


def main() -> None:
    texto = (DOCS / "requisitos.md").read_text(encoding="utf-8")
    if ACESSO.exists():
        texto += "\n" + ACESSO.read_text(encoding="utf-8")
    corpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])
    # A matriz tem sete colunas, por isso a seção 4 sai em página deitada.
    corpo = corpo.replace("<h2>4.", '<section class="larga"><h2>4.', 1)
    corpo = corpo.replace("<h2>5.", "</section><h2>5.", 1)
    pagina = (
        f'<!doctype html><html lang="pt-br"><meta charset="utf-8"><base href="{DOCS.as_uri()}/">'
        f"<title>Documento de requisitos</title><style>{CSS}</style>{CAPA}{corpo}</html>"
    )
    SAIDA.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as pasta:
        origem = Path(pasta) / "documento.html"
        origem.write_text(pagina, encoding="utf-8")
        opcoes = ["--headless=new", "--allow-file-access-from-files", "--no-pdf-header-footer"]
        comando = ["google-chrome", *opcoes, f"--print-to-pdf={SAIDA}", origem.as_uri()]
        subprocess.run(comando, check=True, capture_output=True)
    print(f"Gerado: {SAIDA}")


if __name__ == "__main__":
    main()
