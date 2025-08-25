from __future__ import annotations
import os
import json
import importlib
import traceback
from typing import Any, Dict, List, Union, Optional, Callable

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field, field_validator, ValidationError, RootModel #Pydantic v2 的資料模型與欄位驗證


# ===基本設定===
#API 的標題、描述、版本
APP_TITLE = "Cancer Registry Pipeline API"
APP_DESC = (
    "接收 JSON（單筆或多筆）病例，依規格表做嚴格驗證；"
    "驗證通過後，直接以 JSON 呼叫同層模組 LlamaIndex_CancerRegistry_BestConfig_NoCoT.run_pipeline；"
    "最後將外部模組輸出中的效能評估彙整回傳。"
)
APP_VERSION = "5.1.1"

# === 外部模組/函式名稱 ===
#預設外部入口為 LlamaIndex_CancerRegistry_BestConfig_NoCoT.run_pipeline
DEFAULT_MODULE_BARE = "LlamaIndex_CancerRegistry_BestConfig_NoCoT"
DEFAULT_MODULE_PKG = "canner_registry_api2.LlamaIndex_CancerRegistry_BestConfig_NoCoT"
EXTERNAL_MODULE = os.getenv("EXTERNAL_MODULE", DEFAULT_MODULE_BARE)
EXTERNAL_FUNC = os.getenv("EXTERNAL_FUNC", "run_pipeline")


#===依規格表定義輸入 Schema（多報告）===

_CANCER_TYPES = {
    "LungCancer",
    "BreastCancer",
    "ColorectalCancer",
    "LiverCancer",
    "OralCancer",
    "UterineCancer",
    "ProstateCancer",
    "BladderCancer",
    "CervicalCancer",
    "EsophagealCancer",
    "GastricCancer",
    "HematologicCancer",
    "LaryngealCancer",
    "OvarianCancer",
    "SalivaryGlandCancer",
    "NasopharyngealCancer",
}

_REPORT_TYPES = {0, 1, 2, 3, 4, 99}

#===欄位驗證輔助函式===

#字串長度上限
def _ensure_len_max(name: str, s: Optional[str], maxlen: int, allow_blank: bool = True) -> str:
    if s is None:
        if allow_blank:
            return ""
        raise ValueError(f"{name} 為必要欄位")
    if not isinstance(s, str):
        raise ValueError(f"{name} 必須為字串")
    if (not s) and allow_blank:
        return s
    if len(s) > maxlen:
        raise ValueError(f"{name} 長度不可超過 {maxlen}")
    return s

#字串長度必須剛好
def _ensure_len_exact(name: str, s: Optional[str], exact_len: int) -> str:
    if s is None:
        raise ValueError(f"{name} 為必要欄位")
    if not isinstance(s, str):
        raise ValueError(f"{name} 必須為字串")
    if len(s) != exact_len:
        raise ValueError(f"{name} 長度必須正好 {exact_len}")
    return s

#日期可以是空或8 碼數字
def _ensure_yyyymmdd_or_blank(value: Optional[Union[str, int]], name: str) -> Optional[int]:
    if value in (None, ""):
        return None
    if isinstance(value, int):
        s = str(value)
    elif isinstance(value, str):
        s = value.strip()
    else:
        raise ValueError(f"{name} 必須為 8 碼整數（YYYYMMDD）或空白")
    if len(s) != 8 or not s.isdigit():
        raise ValueError(f"{name} 必須為 8 碼整數（YYYYMMDD）")
    return s

#單筆報告欄位設定，不包含病人資訊
class ReportIn(BaseModel):
    ClinicBookDate: Optional[Union[int, str]] = Field(None, description="就醫日期，8位數 YYYYMMDD 或空白")
    Exam_Date: Optional[Union[int, str]] = Field(None, description="檢查日期，8位數 YYYYMMDD 或空白")
    Exam_Name: Optional[str] = Field(None, description="檢查項目名稱，<=100，可空白")
    ReportContent: str = Field(..., description="報告內容（必填）")
    Report_ID: Optional[str] = Field(None, description="報告代號，<=50，可空白")
    Appointment_ID: Optional[str] = Field(None, description="就醫序號，<=50，可空白")
    Report_Type: int = Field(..., description="報告種類代碼：0/1/2/3/4/99")

    @field_validator("ClinicBookDate")
    @classmethod
    def _v_clinicbookdate(cls, v):
        return _ensure_yyyymmdd_or_blank(v, "ClinicBookDate")

    @field_validator("Exam_Date")
    @classmethod
    def _v_examdate(cls, v):
        return _ensure_yyyymmdd_or_blank(v, "Exam_Date")

    @field_validator("Exam_Name")
    @classmethod
    def _v_examname(cls, v):
        if v in (None, ""):
            return ""
        return _ensure_len_max("Exam_Name", v, 100, allow_blank=True)

    @field_validator("ReportContent")
    @classmethod
    def _v_reportcontent(cls, v):
        if not isinstance(v, str) or v == "":
            raise ValueError("ReportContent 為必要欄位且不可為空")
        return v

    @field_validator("Report_ID")
    @classmethod
    def _v_reportid(cls, v):
        if v in (None, ""):
            return ""
        return _ensure_len_max("Report_ID", v, 50, allow_blank=True)

    @field_validator("Appointment_ID")
    @classmethod
    def _v_appointmentid(cls, v):
        if v in (None, ""):
            return ""
        return _ensure_len_max("Appointment_ID", v, 50, allow_blank=True)

    @field_validator("Report_Type")
    @classmethod
    def _v_reporttype(cls, v):
        if not isinstance(v, int):
            raise ValueError("Report_Type 必須為整數")
        if v not in _REPORT_TYPES:
            raise ValueError(f"Report_Type 只能為 {sorted(_REPORT_TYPES)} 之一")
        return v

#病人基本資訊+所有報告
class AnalyzeReportsIn(BaseModel):
    Patient_ID: str = Field(..., description="病人代號，<=50（nvarchar）")
    Hosp_ID: str = Field(..., description="醫院代號，=10（char）")
    Cancer_Type: str = Field(..., description="癌別，<=20（nvarchar），限定集合")
    Reports: List[ReportIn] = Field(..., description="多筆報告")

    @field_validator("Patient_ID")
    @classmethod
    def _v_patient_id(cls, v):
        return _ensure_len_max("Patient_ID", v, 50, allow_blank=False)

    @field_validator("Hosp_ID")
    @classmethod
    def _v_hosp_id(cls, v):
        return _ensure_len_exact("Hosp_ID", v, 10)

    @field_validator("Cancer_Type")
    @classmethod
    def _v_cancer_type(cls, v):
        v = _ensure_len_max("Cancer_Type", v, 50, allow_blank=False)
        if v not in _CANCER_TYPES:
            raise ValueError(f"Cancer_Type 只能為 {_CANCER_TYPES} 之一")
        return v

#定義可以吃單筆或多筆
class AnyAnalyzeJSON(RootModel[Union[AnalyzeReportsIn, List[AnalyzeReportsIn]]]):
    def as_list(self) -> List[AnalyzeReportsIn]:
        data = self.root
        return data if isinstance(data, list) else [data]


def _dynamic_load_entrypoint() -> Callable[..., Dict[str, Any]]:
    """動態載入外部入口（預設 LlamaIndex_CancerRegistry_BestConfig_NoCoT.run_pipeline）：
    - 先嘗試 EXTERNAL_MODULE；若是預設值再試套件路徑 canner_registry_api2.*
    - 成功時回傳可呼叫的函式物件；全部失敗回 500 並含最後錯誤
    """
    candidate_modules = [EXTERNAL_MODULE]
    if EXTERNAL_MODULE == DEFAULT_MODULE_BARE:
        candidate_modules.append(DEFAULT_MODULE_PKG)

    last_exc: Optional[Exception] = None
    for mod_name in candidate_modules:
        try:
            m = importlib.import_module(mod_name)
            fn = getattr(m, EXTERNAL_FUNC)
            if not callable(fn):
                raise TypeError(f"{mod_name}.{EXTERNAL_FUNC} 不是可呼叫函式")
            return fn
        except Exception as e:
            last_exc = e
            continue

    raise HTTPException(
        status_code=500,
        detail=(
            "無法載入外部模組入口："
            f"候選={candidate_modules}，函式={EXTERNAL_FUNC}；\n"
            f"最後錯誤：{last_exc}\n"
            f"請確認路徑與模組在同層；或使用 EXTERNAL_MODULE 覆寫。"
        ),
    )


def _call_external_with_fallbacks(entry: Callable[..., Any], validated_items: List[Dict[str, Any]]) -> Any:
    """以多種常見參數名呼叫外部函式，提高相容性。
    順序：validated_items→items→payload→data→位置參數
    - TypeError 代表參數名不匹配→嘗試下一種
    - 其他例外則視為外部執行錯誤，直接回 500
    """
    trials = [
        {"validated_items": validated_items},
        {"items": validated_items},
        {"payload": validated_items},
        {"data": validated_items},
        {},  # 直接以位置參數傳 list
    ]

    last_err: Optional[Exception] = None
    for kwargs in trials:
        try:
            if kwargs:
                return entry(**kwargs)
            else:
                return entry(validated_items)
        except TypeError as te:
            last_err = te
            continue
        except Exception as e:
            tb = traceback.format_exc()
            raise HTTPException(status_code=500, detail=f"外部模組執行錯誤：{e}\n{tb}")

    raise HTTPException(
        status_code=500,
        detail=(
            "無法以常見參數名稱呼叫外部函式。"
            f"請確認函式簽章可接受 validated_items/items/payload/data 或位置參數。\n"
            f"最後一次錯誤：{last_err}"
        ),
    )


def _maybe_to_dict(result: Any) -> Dict[str, Any]:
    """把外部回傳包成 dict：
    - 已是 dict → 原樣
    - list/tuple：若內含 dict 取第一個；否則包成 {"result": list(result)}
    - 其他型別：包成 {"result": result}
    """
    if isinstance(result, dict):
        return result
    if isinstance(result, (list, tuple)):
        for obj in result:
            if isinstance(obj, dict):
                return obj
        return {"result": list(result)}
    return {"result": result}


def _extract_evaluation(result: Dict[str, Any]) -> Dict[str, Any]:
    """從外部回傳中抽取評估/指標摘要：
    - 先檢查頂層 keys（evaluation/metrics/...）
    - 若無，嘗試 artifacts/evaluation、metrics/overall 等常見巢狀路徑
    - 回傳一個小的 dict 給前端/使用者快速檢視
    """
    if not isinstance(result, dict):
        return {}
    candidate_keys = [
        "evaluation", "eval", "metrics", "performance", "scores", "report",
        "evaluation_report", "metric", "summary", "results",
    ]
    extracted: Dict[str, Any] = {}
    for k in candidate_keys:
        if k in result and result[k] is not None:
            extracted[k] = result[k]

    def _dig(d: Dict[str, Any], keys: List[str]) -> Optional[Any]:
        cur = d
        for key in keys:
            if not isinstance(cur, dict) or key not in cur:
                return None
            cur = cur[key]
        return cur

    if not extracted:
        for path in [
            ["artifacts", "evaluation"],
            ["artifacts", "metrics"],
            ["metrics", "overall"],
            ["evaluation", "overall"],
        ]:
            val = _dig(result, path)
            if val is not None:
                extracted["/".join(path)] = val
    return extracted


# =========================
# FastAPI
# =========================
app = FastAPI(title=APP_TITLE, description=APP_DESC, version=APP_VERSION)


@app.post("/pipeline/run-json")
async def run_json(payload: Union[Dict[str, Any], List[Dict[str, Any]]]) -> Dict[str, Any]:
    """
    1) 接受單筆或多筆 JSON（每筆皆為 AnalyzeReportsIn）
    2) 逐筆驗證欄位規格
    3) 驗證通過後，以 JSON 呼叫同層外部模組（預設 LlamaIndex_CancerRegistry_BestConfig_NoCoT.run_pipeline）
    4) 抽取效能評估並回傳
    """
    items_raw: List[Dict[str, Any]] = payload if isinstance(payload, list) else [payload]

    valid_items: List[AnalyzeReportsIn] = []
    for i, obj in enumerate(items_raw, start=1):
        try:
            valid_items.append(AnalyzeReportsIn(**obj))
        except ValidationError as ve:
            raise HTTPException(status_code=400, detail=f"第 {i} 筆欄位驗證失敗：{ve.errors()}")

    # 標準化 JSON
    normalized: List[Dict[str, Any]] = [item.model_dump() for item in valid_items]

    # 呼叫外部模組
    entry = _dynamic_load_entrypoint()
    raw_result = _call_external_with_fallbacks(entry, normalized)

    # 轉 dict
    result = _maybe_to_dict(raw_result)

    # 擷取效能摘要
    evaluation_summary = _extract_evaluation(result)

    return {
        "ok": True,
        "schema_version": APP_VERSION,
        "external": {"module": EXTERNAL_MODULE, "func": EXTERNAL_FUNC},
        "validated_data": normalized,
        "evaluation_summary": evaluation_summary,
        "raw_external_result": result,
    }


@app.post("/pipeline/run-json-file")
async def run_json_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    """吃上傳的 .json 檔，讀取並解析後，直接呼叫 run_json() 同流程。"""
    filename = (file.filename or "").lower()
    if not filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="請上傳 .json 檔案")

    try:
        raw_bytes = await file.read()
        payload = json.loads(raw_bytes.decode("utf-8"))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"JSON 解析失敗：{e}")

    return await run_json(payload)


@app.get("/health")
def health() -> Dict[str, Any]:
    """健康檢查：回傳 OK、欄位規格、允許癌別、外部綁定與備註。"""
    return {
        "ok": True,
        "schema": {
            "top_level": [
                "Patient_ID: nvarchar(50)",
                "Hosp_ID: char(10)（必須正好 10）",
                "Cancer_Type: nvarchar(20)（限定集合）",
                "Reports: List[Report]",
            ],
            "report": [
                "ClinicBookDate: int(8)（可空；若有值需 8 碼 YYYYMMDD）",
                "Exam_Date: int(8)（可空；若有值需 8 碼 YYYYMMDD）",
                "Exam_Name: nvarchar(100)（可空）",
                "ReportContent: nvarchar(Max)（必填）",
                "Report_ID: nvarchar(50)（可空）",
                "Appointment_ID: nvarchar(50)（可空）",
                "Report_Type: int(1) ∈ {0,1,2,3,4,99}",
            ],
            "cancer_types_allowed": sorted(list(_CANCER_TYPES)),
        },
        "external_binding": {
            "module": EXTERNAL_MODULE,
            "func": EXTERNAL_FUNC,
            "note": "可用環境變數 EXTERNAL_MODULE 覆寫，或保留 fallback 到 canner_registry_api2.*",
        },
        "notes": "API 先驗證並回傳標準化 JSON，接著呼叫同層外部模組處理並回傳效能評估摘要。",
    }
