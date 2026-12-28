# -*- encoding: utf-8 -*-
# Copyright (c) 2021 RapidOCR Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0.
import json
from pathlib import Path

import pytest
from PIL import Image

from rapidocr.ptbr import collect_inputs
from rapidocr.ptbr_cli import build_parser, main


def test_cli_help_lists_ptbr_options(capsys):
    parser = build_parser()
    help_text = parser.format_help()
    assert "pt-BR" in help_text
    assert "--listar-aliases" in help_text
    assert "--mostrar-config" in help_text
    assert "--verificar-charset" in help_text


def test_cli_listar_aliases(capsys):
    assert main(["--listar-aliases"]) == 0
    output = capsys.readouterr().out
    for alias in ["pt", "pt-br", "portuguese", "por", "latin"]:
        assert alias in output
        assert "latin" in output


def test_cli_mostrar_config(capsys):
    assert main(["--mostrar-config", "--lang", "pt-BR"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["Rec.lang_type"] == "latin"
    assert payload["Rec.ocr_version"] == "PP-OCRv5"
    assert payload["Rec.engine_type"] == "onnxruntime"
    assert payload["EngineConfig.onnxruntime.use_cuda"] is False


def test_cli_mostrar_config_accepts_aliases(capsys):
    for alias in ["pt", "portuguese", "por", "latin"]:
        assert main(["--mostrar-config", "--lang", alias]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["Rec.lang_type"] == "latin"


def test_collect_inputs_from_directory(tmp_path):
    img = tmp_path / "oficio.png"
    Image.new("RGB", (32, 32), "white").save(img)
    (tmp_path / "ignore.txt").write_text("x", encoding="utf-8")
    nested = tmp_path / "lote"
    nested.mkdir()
    Image.new("RGB", (16, 16), "white").save(nested / "pagina.jpg")

    found = collect_inputs([tmp_path])
    names = {path.name for path in found}
    assert names == {"oficio.png", "pagina.jpg"}


def test_collect_inputs_rejects_unknown_suffix(tmp_path):
    path = tmp_path / "planilha.xlsx"
    path.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="Formato não suportado"):
        collect_inputs([path])


def test_cli_requires_input_without_flags():
    with pytest.raises(SystemExit):
        main([])
