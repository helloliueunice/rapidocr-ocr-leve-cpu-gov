# -*- encoding: utf-8 -*-
"""Exemplo: lote de PDFs e imagens de processos/protocolos em CPU."""

from pathlib import Path

from rapidocr.ptbr_cli import main

# Equivale a:
#   rapidocr_ptbr ./documentos --saida ./saida_ocr --formato ambos --lang pt-BR
if __name__ == "__main__":
    entrada = Path("documentos")
    saida = Path("saida_ocr")
    raise SystemExit(
        main([str(entrada), "--saida", str(saida), "--formato", "ambos", "--lang", "pt-BR"])
    )
