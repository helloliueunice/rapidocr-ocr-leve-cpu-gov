# -*- encoding: utf-8 -*-
# Copyright (c) 2021 RapidOCR Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0.
#
# PT-BR adaptation for Brazilian public administration (BBSIA / LIIA-Enap),
# based on RapidAI/RapidOCR. Original copyright notices are preserved.
"""CLI em português para OCR PT-BR em CPU (imagens e PDFs em lote)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from .ptbr import (
    LATIN_DICT_URL_PPOCRV5,
    PTBR_CHARSET,
    RapidOCR_PTBR,
    charset_from_text,
    collect_inputs,
    get_ptbr_params,
    list_ptbr_aliases,
    missing_ptbr_chars,
    render_pdf_pages,
    resolve_ptbr_lang,
)
from .utils.typings import OCRVersion


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rapidocr_ptbr",
        description=(
            "OCR local em português do Brasil (CPU / ONNX Runtime) para documentos "
            "públicos: ofícios, PDFs digitalizados, tabelas e processos."
        ),
    )
    parser.add_argument(
        "entradas",
        nargs="*",
        help="Arquivos ou pastas com imagens/PDFs.",
    )
    parser.add_argument(
        "-o",
        "--saida",
        type=Path,
        default=None,
        help="Pasta de saída para .txt/.json. Se omitida, imprime no terminal.",
    )
    parser.add_argument(
        "--lang",
        default="pt-BR",
        help="Idioma/alias: pt, pt-BR, portuguese, por ou latin. Padrão: pt-BR.",
    )
    parser.add_argument(
        "--ocr-version",
        choices=[OCRVersion.PPOCRV5.value, OCRVersion.PPOCRV4.value],
        default=OCRVersion.PPOCRV5.value,
        help="Família do modelo latino. Padrão: PP-OCRv5 (recomendado para PT-BR).",
    )
    parser.add_argument(
        "--formato",
        choices=["txt", "json", "ambos"],
        default="txt",
        help="Formato gravado quando --saida é informado.",
    )
    parser.add_argument(
        "--pdf-scale",
        type=float,
        default=2.0,
        help="Escala de rasterização do PDF. Padrão: 2.0.",
    )
    parser.add_argument(
        "--listar-aliases",
        action="store_true",
        help="Lista os aliases PT-BR aceitos e encerra.",
    )
    parser.add_argument(
        "--mostrar-config",
        action="store_true",
        help="Mostra os parâmetros RapidOCR do preset PT-BR e encerra.",
    )
    parser.add_argument(
        "--verificar-charset",
        action="store_true",
        help="Confere se o dicionário latino contém os caracteres do português.",
    )
    return parser


def _ocr_image(engine: RapidOCR_PTBR, image) -> dict:
    result = engine(image)
    txts = list(result.txts or [])
    scores = [float(s) for s in (result.scores or [])]
    return {
        "texto": "\n".join(txts),
        "linhas": txts,
        "scores": scores,
        "quantidade": len(txts),
    }


def _write_outputs(base: Path, payload: dict, formato: str) -> None:
    base.parent.mkdir(parents=True, exist_ok=True)
    if formato in {"txt", "ambos"}:
        base.with_suffix(".txt").write_text(payload["texto"] + "\n", encoding="utf-8")
    if formato in {"json", "ambos"}:
        base.with_suffix(".json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def verificar_charset_ptbr(dict_url: str = LATIN_DICT_URL_PPOCRV5) -> List[str]:
    import requests

    response = requests.get(dict_url, timeout=60)
    response.raise_for_status()
    text = response.content.decode("utf-8")
    missing = missing_ptbr_chars(charset_from_text(text))
    return missing


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.listar_aliases:
        print("Aliases PT-BR (resolvem para o reconhecedor latino):")
        for alias in list_ptbr_aliases():
            print(f"  {alias} -> {resolve_ptbr_lang(alias)}")
        return 0

    if args.mostrar_config:
        params = get_ptbr_params(lang=args.lang, ocr_version=args.ocr_version)
        printable = {
            key: (value.value if hasattr(value, "value") else value)
            for key, value in params.items()
        }
        print(json.dumps(printable, ensure_ascii=False, indent=2))
        return 0

    if args.verificar_charset:
        missing = verificar_charset_ptbr()
        if missing:
            print("Caracteres PT-BR ausentes no dicionário latino PP-OCRv5:")
            print(" ".join(missing))
            return 1
        print(
            "Dicionário latino PP-OCRv5 contém os caracteres do português brasileiro: "
            + PTBR_CHARSET
        )
        return 0

    if not args.entradas:
        parser.error("informe ao menos um arquivo ou pasta, ou use --listar-aliases/--mostrar-config")

    resolve_ptbr_lang(args.lang)
    arquivos = collect_inputs(args.entradas)
    engine = RapidOCR_PTBR(lang=args.lang, ocr_version=args.ocr_version)

    resultados = []
    for arquivo in arquivos:
        if arquivo.suffix.lower() == ".pdf":
            paginas = render_pdf_pages(arquivo, scale=args.pdf_scale)
            paginas_payload = []
            textos = []
            for idx, pagina in enumerate(paginas, start=1):
                item = _ocr_image(engine, pagina)
                item["pagina"] = idx
                paginas_payload.append(item)
                textos.append(f"--- página {idx} ---\n{item['texto']}".rstrip())
            payload = {
                "arquivo": str(arquivo),
                "tipo": "pdf",
                "paginas": paginas_payload,
                "texto": "\n\n".join(textos),
            }
        else:
            item = _ocr_image(engine, arquivo)
            payload = {
                "arquivo": str(arquivo),
                "tipo": "imagem",
                **item,
            }

        resultados.append(payload)
        if args.saida is None:
            print(f"===== {arquivo} =====")
            print(payload["texto"])
            print()
        else:
            destino = Path(args.saida) / arquivo.stem
            _write_outputs(destino, payload, args.formato)

    if args.saida is not None:
        resumo = Path(args.saida) / "resumo_ocr_ptbr.json"
        resumo.parent.mkdir(parents=True, exist_ok=True)
        resumo.write_text(
            json.dumps(resultados, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Resultados gravados em {Path(args.saida).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
