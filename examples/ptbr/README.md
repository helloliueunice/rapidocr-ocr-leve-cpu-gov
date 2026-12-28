# Exemplos PT-BR (BBSIA / gestão pública)

Estes exemplos usam o preset `pt-BR` do RapidOCR em CPU, com ONNX Runtime.

## Ofício digitalizado

```bash
python examples/ptbr/ocr_oficio.py
```

## Lote de PDFs, processos e tabelas

```bash
rapidocr_ptbr ./documentos --saida ./saida_ocr --formato ambos --lang pt-BR
# ou
python examples/ptbr/ocr_lote_documentos.py
```

A execução é local. Nenhum documento é enviado a serviço externo de OCR.
Consulte [README_pt-BR.md](../../README_pt-BR.md) para instalação, LGPD e licença.
