# RapidOCR PT-BR — OCR leve em CPU para a gestão pública brasileira

> **Adaptação em português do Brasil (pt-BR)** do projeto oficial
> [RapidAI/RapidOCR](https://github.com/RapidAI/RapidOCR), voltada ao uso em
> **CPU / ONNX Runtime** na administração pública (BBSIA / LIIA-Enap).
>
> O código-fonte original, a licença **Apache-2.0** e os avisos de copyright da
> equipe RapidOCR foram preservados. Esta árvore **não substitui** o upstream:
> é uma adaptação documentada para documentos em português do Brasil.

Documentação original em inglês: [README.md](./README.md).

---

## O que o RapidOCR faz

O RapidOCR é um toolkit de OCR (reconhecimento óptico de caracteres) de código
aberto. Ele:

1. **detecta** regiões de texto na página;
2. **classifica** a orientação da linha (texto de cabeça para baixo);
3. **reconhece** os caracteres e devolve o texto, a confiança e as caixas.

A inferência padrão desta adaptação roda em **CPU**, via **ONNX Runtime**, sem
GPU. Isso permite instalar o OCR em notebooks, servidores modestos e ambientes
de prefeituras, secretarias e órgãos que não dispõem de aceleradores.

O RapidOCR converte modelos da família PaddleOCR (PP-OCR) para formatos de
implantação leves. Os créditos dos modelos e da engenharia original permanecem
com os respectivos autores (veja [Licença](#licença-apache-20)).

---

## Preset `pt-BR`

O RapidOCR original reconhece, por padrão, chinês/inglês (`lang_type: ch`,
PP-OCRv6). Esta adaptação **não altera** esses parâmetros originais.

Para português do Brasil, use o preset `pt-BR`, que seleciona:

| Componente | Valor do preset | Motivo |
|---|---|---|
| Motor | ONNX Runtime, `use_cuda: false` | CPU, inclusive em servidor modesto |
| Detecção | PP-OCRv5 mobile | leve e estável em CPU |
| Classificação de linha | PP-OCRv5 mobile | corrige páginas invertidas |
| Reconhecimento | **latino** PP-OCRv5 mobile (`latin`) | alfabeto latino com diacríticos |

Aliases aceitos (todos resolvem para o reconhecedor latino no preset):

- `pt`
- `pt-BR` / `pt_br` / `ptbr`
- `portuguese` / `portugues`
- `por`
- `latin`

O dicionário latino do **PP-OCRv5** contém os caracteres do português
brasileiro: `á, à, â, ã, é, ê, í, ó, ô, õ, ú, ç` e as maiúsculas
correspondentes. O preset usa PP-OCRv5 por esse motivo. O PP-OCRv4 latino
permanece disponível por compatibilidade, mas o dicionário legado é menor.

Os parâmetros originais do RapidOCR continuam válidos. Você pode misturar o
preset com ajustes já existentes, por exemplo `Global.text_score`.

---

## Instalação em CPU (sem GPU)

Requisitos: Python 3.8 a 3.13, Linux/Windows/macOS. Não é necessária GPU.

```bash
# Na raiz deste repositório
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -U pip
pip install -e "./python[ptbr]"
```

O extra `ptbr` instala `onnxruntime` (CPU) e `pypdfium2` (leitura de PDF).
Se preferir só o motor:

```bash
pip install -e ./python
pip install onnxruntime
# opcional, para PDF:
pip install pypdfium2
```

Na **primeira execução**, os modelos ONNX são baixados e ficam em cache local
(`python/rapidocr/models/`). Depois disso, o OCR pode rodar **offline**.

### Servidores modestos e prefeituras

- Use o preset mobile (padrão do `pt-BR`).
- Prefira imagens com lado maior até cerca de 2000 px (`Global.max_side_len`).
- Em máquinas com pouca RAM, processe um arquivo por vez.
- Limite threads se o servidor compartilhar CPU:

```python
from rapidocr import RapidOCR_PTBR

engine = RapidOCR_PTBR(
    lang="pt-BR",
    params={"EngineConfig.onnxruntime.intra_op_num_threads": 2},
)
```

---

## Uso em Python

```python
from rapidocr import RapidOCR_PTBR

engine = RapidOCR_PTBR(lang="pt-BR")  # também aceita lang="pt" ou lang="latin"
resultado = engine("oficio.png")
print(resultado)
print(resultado.txts)
```

Equivalente com a API original do RapidOCR, sem quebrar parâmetros já usados:

```python
from rapidocr import RapidOCR, get_ptbr_params

engine = RapidOCR(params=get_ptbr_params(lang="pt-BR"))
resultado = engine("processo_digitalizado.jpg")
```

Também é possível apontar para o arquivo de configuração do preset:

```python
from rapidocr import RapidOCR

engine = RapidOCR(config_path="python/rapidocr/config_ptbr.yaml")
```

---

## Uso na linha de comando

O comando original `rapidocr` permanece disponível.

O comando desta adaptação é `rapidocr_ptbr`:

```bash
# aliases e configuração
rapidocr_ptbr --listar-aliases
rapidocr_ptbr --mostrar-config --lang pt-BR
rapidocr_ptbr --verificar-charset

# uma imagem
rapidocr_ptbr oficio.png

# PDF digitalizado
rapidocr_ptbr processo.pdf --saida ./saida_ocr --formato ambos

# lote (pasta com ofícios, PDFs, tabelas e processos)
rapidocr_ptbr ./documentos --saida ./saida_ocr --formato ambos --lang pt-BR
```

Exemplos prontos: [examples/ptbr/](./examples/ptbr/).

### Documentos públicos típicos

- ofícios e memorandos digitalizados;
- PDFs de processos administrativos;
- páginas de protocolo, portarias e extratos;
- tabelas e listagens (o OCR devolve linhas; a remontagem tabular pode ser feita depois).

Dicas:

- prefira 200 a 300 DPI na digitalização;
- evite fotos inclinadas demais; o classificador corrige 180°, não perspectiva extrema;
- carimbos e assinaturas podem gerar ruído — revise o texto antes de juntar ao processo.

---

## LGPD e execução local

O preset `pt-BR` foi pensado para tratamento de documentos públicos:

- a inferência ocorre **na máquina local** (CPU);
- depois do download inicial dos modelos, o fluxo pode ficar **offline**;
- esta adaptação **não envia** imagens, PDFs ou textos a API de OCR na nuvem;
- grave as saídas (`--saida`) em volume com controle de acesso do órgão;
- não publique documentos com dados pessoais em repositórios ou pastas compartilhadas sem base legal.

A primeira execução precisa de rede **somente** para baixar os modelos oficiais
do RapidOCR (ModelScope). Os documentos em si não são transmitidos nesse passo.

Ainda assim, o órgão controlador deve observar a LGPD (Lei 13.709/2018):
minimização, finalidade, segurança e registro das operações com dados pessoais.

---

## Compatibilidade com o RapidOCR original

- `RapidOCR()` sem argumentos continua com o padrão upstream (PP-OCRv6, `ch`).
- `rapidocr` CLI original permanece.
- `LICENSE` (Apache-2.0) e `python/LICENSE` estão intactos.
- Aliases novos (`pt-BR`, `portuguese`, `por`) foram acrescentados às rotas de
  modelo; `pt` no PP-OCRv6 continua apontando para o modelo multilíngue original.

---

## Testes

```bash
cd python
pytest tests/test_ptbr_preset.py tests/test_ptbr_cli.py tests/test_ptbr_ocr_smoke.py -q
```

Os testes cobrem o preset `pt-BR`/`latin`, a resolução de aliases, a CLI e um
smoke de OCR em CPU.

---

## Licença Apache-2.0

- Código e engenharia: copyright **RapidOCR Authors**, licença
  [Apache License 2.0](./LICENSE).
- Modelos: derivados do PaddleOCR, redistribuídos sob Apache-2.0; detalhes em
  [python/MODEL_LICENSES.md](./python/MODEL_LICENSES.md).
- Esta adaptação PT-BR (BBSIA / LIIA-Enap) mantém a mesma licença e os avisos
  originais. Qualquer redistribuição deve conservar `LICENSE` e os créditos do
  upstream [RapidAI/RapidOCR](https://github.com/RapidAI/RapidOCR).

```bibtex
@misc{RapidOCR 2021,
    title={{Rapid OCR}: OCR Toolbox},
    author={RapidAI Team},
    howpublished = {\url{https://github.com/RapidAI/RapidOCR}},
    year={2021}
}
```
