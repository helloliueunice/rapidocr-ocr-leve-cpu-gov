from typing import List

from .main import RapidOCR as RapidOCR
from .utils.download_models import download_models as download_models
from .utils.load_image import LoadImageError as LoadImageError
from .utils.typings import EngineType as EngineType
from .utils.typings import LangCls as LangCls
from .utils.typings import LangDet as LangDet
from .utils.typings import LangRec as LangRec
from .utils.typings import ModelType as ModelType
from .utils.typings import OCRVersion as OCRVersion
from .utils.vis_res import VisRes as VisRes
from .ptbr import RapidOCR_PTBR as RapidOCR_PTBR
from .ptbr import get_ptbr_params as get_ptbr_params
from .ptbr import resolve_ptbr_lang as resolve_ptbr_lang

__all__: List[str]
