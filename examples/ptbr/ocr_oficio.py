# -*- encoding: utf-8 -*-
"""Exemplo: OCR de um ofício público em português do Brasil, 100% local em CPU."""

from rapidocr import RapidOCR_PTBR

engine = RapidOCR_PTBR(lang="pt-BR")

# Troque pelo caminho do ofício digitalizado (PNG/JPG) ou de uma página exportada.
resultado = engine("oficio.png")
print(resultado)

if resultado.txts:
    print("\n".join(resultado.txts))
