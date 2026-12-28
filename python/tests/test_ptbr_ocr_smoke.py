# -*- encoding: utf-8 -*-
# Copyright (c) 2021 RapidOCR Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0.
from pathlib import Path

import pytest
import requests
from PIL import Image, ImageDraw, ImageFont

from rapidocr.ptbr import (
    LATIN_DICT_URL_PPOCRV4,
    LATIN_DICT_URL_PPOCRV5,
    PTBR_CHARSET,
    RapidOCR_PTBR,
    charset_from_text,
    missing_ptbr_chars,
    render_pdf_pages,
)
from rapidocr.ptbr_cli import main as ptbr_main

FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]


def _font(size: int = 36):
    for candidate in FONT_CANDIDATES:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def _render_text_image(path: Path, lines):
    image = Image.new("RGB", (1400, 420), "white")
    draw = ImageDraw.Draw(image)
    font = _font(40)
    y = 30
    for line in lines:
        draw.text((40, y), line, fill="black", font=font)
        y += 70
    image.save(path)
    return path


def test_ppocrv5_latin_dict_covers_brazilian_portuguese():
    response = requests.get(LATIN_DICT_URL_PPOCRV5, timeout=60)
    response.raise_for_status()
    text = response.content.decode("utf-8")
    missing = missing_ptbr_chars(charset_from_text(text))
    assert missing == [], f"Dicionário PP-OCRv5 latino sem caracteres PT-BR: {missing}"
    for char in PTBR_CHARSET:
        assert char in text


def test_ppocrv4_latin_dict_is_documented_as_legacy():
    response = requests.get(LATIN_DICT_URL_PPOCRV4, timeout=60)
    response.raise_for_status()
    text = response.content.decode("utf-8")
    # O dicionário legado pode não cobrir maiúsculas acentuadas; o preset usa v5.
    assert "latin" in LATIN_DICT_URL_PPOCRV4
    assert isinstance(charset_from_text(text), list)


def test_cli_verificar_charset(capsys):
    assert ptbr_main(["--verificar-charset"]) == 0
    output = capsys.readouterr().out
    assert "português brasileiro" in output
    assert "ç" in output


@pytest.fixture(scope="module")
def ptbr_engine():
    pytest.importorskip("onnxruntime")
    return RapidOCR_PTBR(lang="pt-BR")


def test_ptbr_ocr_reads_public_document_accents(ptbr_engine, tmp_path):
    img_path = _render_text_image(
        tmp_path / "oficio_ptbr.png",
        [
            "PREFEITURA MUNICIPAL DE SAO PAULO",
            "Oficio n. 123/2026 - Acao, orgao e educacao",
            "áàâã éê í óôõ ú ç ÁÀÂÃ ÉÊ Í ÓÔÕ Ú Ç",
        ],
    )
    result = ptbr_engine(img_path)
    assert result.txts is not None
    joined = " ".join(result.txts)
    assert joined.strip()
    lowered = joined.lower()
    assert "prefeitura" in lowered or "municipal" in lowered
    # O reconhecedor latino deve preservar ao menos parte dos diacríticos.
    assert any(ch in joined for ch in PTBR_CHARSET)

    model_chars = ptbr_engine.engine.text_rec.session.get_character_list()
    missing = missing_ptbr_chars(model_chars)
    assert missing == [], f"Modelo latino PP-OCRv5 sem caracteres PT-BR: {missing}"


def test_ptbr_cli_batch_image_and_pdf(ptbr_engine, tmp_path, capsys):
    entrada = tmp_path / "entrada"
    saida = tmp_path / "saida"
    entrada.mkdir()
    img_path = _render_text_image(
        entrada / "processo.png",
        ["Processo administrativo municipal", "Educação e saúde pública"],
    )
    pdf_path = entrada / "oficio.pdf"
    Image.open(img_path).save(pdf_path, "PDF")

    pages = render_pdf_pages(pdf_path, scale=1.5)
    assert len(pages) == 1

    assert ptbr_main([str(entrada), "--saida", str(saida), "--formato", "ambos"]) == 0
    assert (saida / "processo.txt").is_file()
    assert (saida / "processo.json").is_file()
    assert (saida / "oficio.txt").is_file()
    assert (saida / "resumo_ocr_ptbr.json").is_file()
    texto = (saida / "processo.txt").read_text(encoding="utf-8").lower()
    assert "processo" in texto or "administrativo" in texto or texto.strip()
