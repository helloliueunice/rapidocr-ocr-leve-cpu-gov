# -*- encoding: utf-8 -*-
# Copyright (c) 2021 RapidOCR Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0.
from pathlib import Path

import pytest

from rapidocr import RapidOCR, get_ptbr_params, resolve_ptbr_lang
from rapidocr.ptbr import (
    PTBR_CHARSET,
    get_ptbr_config_path,
    list_ptbr_aliases,
    missing_ptbr_chars,
)
from rapidocr.utils.model_resolver import route_to_model_key
from rapidocr.utils.parse_parameters import ParseParams
from rapidocr.utils.typings import (
    EngineType,
    LangRec,
    ModelType,
    OCRVersion,
    TaskType,
)

ROOT = Path(__file__).resolve().parents[2]
PYTHON_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CFG = PYTHON_ROOT / "rapidocr" / "config.yaml"


@pytest.mark.parametrize(
    "alias",
    ["pt", "pt-BR", "pt_BR", "PT-br", "portuguese", "por", "latin", "ptbr"],
)
def test_ptbr_aliases_resolve_to_latin(alias):
    assert resolve_ptbr_lang(alias) == "latin"


def test_ptbr_aliases_include_required_tokens():
    aliases = set(list_ptbr_aliases())
    for required in ["pt", "pt-br", "portuguese", "por", "latin"]:
        assert required in aliases


def test_unknown_alias_raises():
    with pytest.raises(ValueError, match="não é um alias PT-BR"):
        resolve_ptbr_lang("ch")


@pytest.mark.parametrize(
    "alias,version,expected",
    [
        ("pt", OCRVersion.PPOCRV5, "latin_PP-OCRv5_rec_mobile"),
        ("pt-BR", OCRVersion.PPOCRV5, "latin_PP-OCRv5_rec_mobile"),
        ("portuguese", OCRVersion.PPOCRV5, "latin_PP-OCRv5_rec_mobile"),
        ("por", OCRVersion.PPOCRV5, "latin_PP-OCRv5_rec_mobile"),
        ("latin", OCRVersion.PPOCRV5, "latin_PP-OCRv5_rec_mobile"),
        ("pt", OCRVersion.PPOCRV4, "latin_PP-OCRv3_rec_mobile"),
        ("pt-BR", OCRVersion.PPOCRV4, "latin_PP-OCRv3_rec_mobile"),
        ("latin", OCRVersion.PPOCRV4, "latin_PP-OCRv3_rec_mobile"),
    ],
)
def test_aliases_route_to_latin_recognizer(alias, version, expected):
    model_key = route_to_model_key(TaskType.REC, version, alias, ModelType.MOBILE)
    assert model_key == expected


@pytest.mark.parametrize("alias", ["pt", "pt-BR", "portuguese", "por"])
def test_ppocrv6_portuguese_aliases_keep_original_pt_route(alias):
    model_key = route_to_model_key(
        TaskType.REC, OCRVersion.PPOCRV6, alias, ModelType.SMALL
    )
    assert model_key == "multi_PP-OCRv6_rec_small"


def test_original_default_lang_is_unchanged():
    cfg = ParseParams.load(DEFAULT_CFG)
    assert cfg.Rec.lang_type == LangRec.CH
    assert cfg.Rec.ocr_version == OCRVersion.PPOCRV6
    assert cfg.Det.ocr_version == OCRVersion.PPOCRV6
    engine = RapidOCR()
    assert engine.cfg.Rec.lang_type == LangRec.CH
    assert engine.cfg.Rec.engine_type == EngineType.ONNXRUNTIME


def test_ptbr_config_file_uses_latin_cpu_profile():
    cfg = ParseParams.load(get_ptbr_config_path())
    assert cfg.Rec.lang_type == "latin" or cfg.Rec.lang_type == LangRec.LATIN
    assert cfg.Rec.ocr_version == OCRVersion.PPOCRV5
    assert cfg.Rec.model_type == ModelType.MOBILE
    assert cfg.Rec.engine_type == EngineType.ONNXRUNTIME
    assert cfg.Det.ocr_version == OCRVersion.PPOCRV5
    assert cfg.EngineConfig.onnxruntime.use_cuda is False


def test_get_ptbr_params_defaults():
    params = get_ptbr_params()
    assert params["Rec.lang_type"] == "latin"
    assert params["Rec.ocr_version"] == OCRVersion.PPOCRV5
    assert params["Rec.engine_type"] == EngineType.ONNXRUNTIME
    assert params["Rec.model_type"] == ModelType.MOBILE
    assert params["EngineConfig.onnxruntime.use_cuda"] is False


def test_get_ptbr_params_accepts_original_rapidocr_overrides():
    params = get_ptbr_params(
        lang="por",
        extra={"Global.text_score": 0.6, "Global.max_side_len": 1600},
    )
    assert params["Rec.lang_type"] == "latin"
    assert params["Global.text_score"] == 0.6
    assert params["Global.max_side_len"] == 1600


def test_ptbr_preset_rejects_ppocrv6():
    with pytest.raises(ValueError, match="PP-OCRv6"):
        get_ptbr_params(ocr_version="PP-OCRv6")


def test_missing_ptbr_chars_detects_complete_and_incomplete_sets():
    assert missing_ptbr_chars(PTBR_CHARSET) == []
    missing = missing_ptbr_chars("abcABC")
    assert "ç" in missing
    assert "ã" in missing


def test_license_and_upstream_credit_are_preserved():
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    python_license = (PYTHON_ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in license_text
    assert "Version 2.0, January 2004" in license_text
    assert "Copyright (c) 2021 RapidOCR Authors. All rights reserved." in license_text
    assert license_text == python_license

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_pt = (ROOT / "README_pt-BR.md").read_text(encoding="utf-8")
    assert "README_pt-BR.md" in readme.splitlines()[0] or "README_pt-BR.md" in "\n".join(
        readme.splitlines()[:12]
    )
    assert "RapidAI/RapidOCR" in readme_pt
    assert "Apache-2.0" in readme_pt
    assert "BBSIA" in readme_pt
    assert "LIIA-Enap" in readme_pt
