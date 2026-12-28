# -*- encoding: utf-8 -*-
# Copyright (c) 2021 RapidOCR Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0.
#
# PT-BR adaptation for Brazilian public administration (BBSIA / LIIA-Enap),
# based on RapidAI/RapidOCR. Original copyright notices are preserved.
"""Preset e utilitários de OCR em português do Brasil (CPU / ONNX Runtime)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

from .utils.typings import EngineType, LangRec, ModelType, OCRVersion

PTBR_CHARSET = "áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ"
PTBR_REC_LANG = "latin"
PTBR_DEFAULT_ALIAS = "pt-BR"
LATIN_DICT_URL_PPOCRV5 = (
    "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/"
    "paddle/PP-OCRv5/rec/latin_PP-OCRv5_rec_mobile/ppocrv5_latin_dict.txt"
)
LATIN_DICT_URL_PPOCRV4 = (
    "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/"
    "paddle/PP-OCRv4/rec/latin_PP-OCRv3_rec_mobile/latin_dict.txt"
)

# Aliases aceitos pelo preset PT-BR. Todos resolvem para o reconhecedor latino.
PTBR_LANG_ALIASES = {
    "pt": PTBR_REC_LANG,
    "pt-br": PTBR_REC_LANG,
    "pt_br": PTBR_REC_LANG,
    "ptbr": PTBR_REC_LANG,
    "portuguese": PTBR_REC_LANG,
    "portugues": PTBR_REC_LANG,
    "português": PTBR_REC_LANG,
    "por": PTBR_REC_LANG,
    "latin": PTBR_REC_LANG,
    "latim": PTBR_REC_LANG,
}

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PDF_SUFFIXES = {".pdf"}
SUPPORTED_SUFFIXES = IMAGE_SUFFIXES | PDF_SUFFIXES

_PTBR_CFG_PATH = Path(__file__).resolve().parent / "config_ptbr.yaml"


def normalize_lang_token(lang: Union[str, LangRec, None]) -> str:
    if lang is None:
        return PTBR_DEFAULT_ALIAS.lower()
    value = lang.value if isinstance(lang, LangRec) else str(lang)
    return value.strip().lower()


def resolve_ptbr_lang(lang: Union[str, LangRec, None] = PTBR_DEFAULT_ALIAS) -> str:
    """Resolve aliases PT-BR (`pt`, `pt-BR`, `portuguese`, `por`, `latin`) para `latin`."""
    token = normalize_lang_token(lang)
    candidates = (
        token,
        token.replace("_", "-"),
        token.replace("-", "_"),
        token.replace("-", "").replace("_", ""),
    )
    for candidate in candidates:
        if candidate in PTBR_LANG_ALIASES:
            return PTBR_LANG_ALIASES[candidate]
    aliases = ", ".join(sorted(set(PTBR_LANG_ALIASES)))
    raise ValueError(
        f"Idioma {lang!r} não é um alias PT-BR suportado. Use um destes: {aliases}."
    )


def list_ptbr_aliases() -> List[str]:
    return sorted(PTBR_LANG_ALIASES)


def missing_ptbr_chars(characters: Iterable[str]) -> List[str]:
    available = set(characters)
    return [ch for ch in PTBR_CHARSET if ch not in available]


def charset_from_text(text: str) -> List[str]:
    chars: List[str] = []
    for line in text.splitlines():
        if line == "":
            continue
        chars.append(line)
    return chars


def get_ptbr_config_path() -> Path:
    return _PTBR_CFG_PATH


def get_ptbr_params(
    lang: Union[str, LangRec, None] = PTBR_DEFAULT_ALIAS,
    ocr_version: Union[str, OCRVersion] = OCRVersion.PPOCRV5,
    model_type: Union[str, ModelType] = ModelType.MOBILE,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Monta parâmetros RapidOCR para o preset PT-BR em CPU/ONNX Runtime.

    Os parâmetros originais do RapidOCR continuam válidos: este dicionário só
    preenche o perfil padrão voltado ao português do Brasil.
    """
    rec_lang = resolve_ptbr_lang(lang)
    version = ocr_version.value if isinstance(ocr_version, OCRVersion) else str(ocr_version)
    model = model_type.value if isinstance(model_type, ModelType) else str(model_type)

    if version == OCRVersion.PPOCRV6.value:
        raise ValueError(
            "O preset PT-BR usa o reconhecedor latino PP-OCRv5/PP-OCRv4. "
            "PP-OCRv6 não publica modelo `latin`; use PP-OCRv5 (padrão) ou PP-OCRv4."
        )
    if version not in {OCRVersion.PPOCRV5.value, OCRVersion.PPOCRV4.value}:
        raise ValueError(
            f"Versão OCR {version!r} não suportada no preset PT-BR. Use PP-OCRv5 ou PP-OCRv4."
        )
    if model != ModelType.MOBILE.value:
        raise ValueError(
            "O preset PT-BR em CPU usa modelos mobile. "
            f"model_type={model!r} não é suportado neste perfil."
        )

    det_version = OCRVersion.PPOCRV5 if version == OCRVersion.PPOCRV5.value else OCRVersion.PPOCRV4
    cls_version = OCRVersion.PPOCRV5 if version == OCRVersion.PPOCRV5.value else OCRVersion.PPOCRV4

    params: Dict[str, Any] = {
        "Det.engine_type": EngineType.ONNXRUNTIME,
        "Det.lang_type": "ch",
        "Det.model_type": ModelType.MOBILE,
        "Det.ocr_version": det_version,
        "Cls.engine_type": EngineType.ONNXRUNTIME,
        "Cls.lang_type": "ch",
        "Cls.model_type": ModelType.MOBILE,
        "Cls.ocr_version": cls_version,
        "Rec.engine_type": EngineType.ONNXRUNTIME,
        "Rec.lang_type": rec_lang,
        "Rec.model_type": ModelType.MOBILE,
        "Rec.ocr_version": OCRVersion(version),
        "EngineConfig.onnxruntime.use_cuda": False,
    }
    if extra:
        params.update(extra)
    return params


class RapidOCR_PTBR:
    """Atalho do RapidOCR já configurado para português do Brasil em CPU."""

    def __init__(
        self,
        lang: Union[str, LangRec, None] = PTBR_DEFAULT_ALIAS,
        ocr_version: Union[str, OCRVersion] = OCRVersion.PPOCRV5,
        params: Optional[Dict[str, Any]] = None,
        config_path: Optional[str] = None,
    ):
        from .main import RapidOCR

        merged = get_ptbr_params(lang=lang, ocr_version=ocr_version)
        if params:
            merged.update(params)
        cfg_path = config_path or str(get_ptbr_config_path())
        self.lang = resolve_ptbr_lang(lang)
        self.engine = RapidOCR(config_path=cfg_path, params=merged)

    def __call__(self, img_content: Any, **kwargs: Any):
        return self.engine(img_content, **kwargs)

    def __getattr__(self, name: str):
        return getattr(self.engine, name)


def collect_inputs(paths: Sequence[Union[str, Path]]) -> List[Path]:
    collected: List[Path] = []
    for raw in paths:
        path = Path(raw).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"Caminho não encontrado: {path}")
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_SUFFIXES:
                    collected.append(child)
            continue
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            raise ValueError(
                f"Formato não suportado: {path.suffix}. "
                "Use imagem (jpg/png/tif/webp) ou PDF."
            )
        collected.append(path)
    if not collected:
        raise ValueError("Nenhum arquivo de imagem ou PDF foi encontrado.")
    return collected


def render_pdf_pages(pdf_path: Union[str, Path], scale: float = 2.0) -> List[Any]:
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise ImportError(
            "Para ler PDF, instale o extra de PDF: pip install pypdfium2"
        ) from exc

    document = pdfium.PdfDocument(str(pdf_path))
    pages = []
    try:
        for index in range(len(document)):
            page = document[index]
            bitmap = page.render(scale=scale)
            pages.append(bitmap.to_pil())
            page.close()
    finally:
        document.close()
    return pages
