from __future__ import annotations
import os
import json
import importlib
import traceback
from typing import Any, Dict, Optional, Callable, Union, List

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field, field_validator, ValidationError  # Pydantic v2

# =========================
# 基本設定
# =========================
APP_TITLE = "Cancer Registry Pipeline API (results-only)"
APP_DESC = (
    "接收單筆 JSON 病例，進行嚴格驗證後，呼叫外部模組 run_pipeline；"
    "外部只需回傳 {'results': [...] }，本 API 亦只回傳 results。"
)
APP_VERSION = "5.1.1"

# =========================
# 外部模組/函式綁定（可用環境變數覆寫）
# =========================
DEFAULT_MODULE_BARE = "LlamaIndex_CancerRegistry_BestConfig_NoCoT"
DEFAULT_MODULE_PKG = "canner_registry_api2.LlamaIndex_CancerRegistry_BestConfig_NoCoT"
EXTERNAL_MODULE = os.getenv("EXTERNAL_MODULE", DEFAULT_MODULE_BARE)
EXTERNAL_FUNC = os.getenv("EXTERNAL_FUNC", "run_pipeline")

# =========================
# 資料驗證規格
# =========================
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

def _ensure_len_exact(name: str, s: Optional[str], exact_len: int) -> str:
    if s is None:
        raise ValueError(f"{name} 為必要欄位")
    if not isinstance(s, str):
        raise ValueError(f"{name} 必須為字串")
    if len(s) != exact_len:
        raise ValueError(f"{name} 長度必須正好 {exact_len}")
    return s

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
    return s  # 若要 int 可再轉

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

# =========================
# 動態載入外部入口（單一病人版）
# =========================
def _dynamic_load_entrypoint() -> Callable[..., Dict[str, Any]]:
    """
    動態載入外部入口（預設 LlamaIndex_CancerRegistry_BestConfig_NoCoT.run_pipeline）：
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

# =========================
# FastAPI
# =========================
app = FastAPI(title=APP_TITLE, description=APP_DESC, version=APP_VERSION)

@app.post("/pipeline/run-json")
async def run_json(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    接受『單筆病人 JSON』（AnalyzeReportsIn），驗證通過後只回傳外部管線的 results。
    """
    # 1) 驗證
    try:
        item = AnalyzeReportsIn(**payload)
    except ValidationError as ve:
        raise HTTPException(status_code=400, detail=f"欄位驗證失敗：{ve.errors()}")

    normalized: Dict[str, Any] = item.model_dump()

    # 2) 呼叫外部（單一病人）
    entry = _dynamic_load_entrypoint()
    try:
        raw_result = entry(normalized)  # 期望外部只回 {"results": [...]}
    except TypeError as te:
        tb = traceback.format_exc()
        raise HTTPException(
            status_code=500,
            detail=(
                "外部模組呼叫失敗：函式簽章可能不相容（請改為 run_pipeline(item: dict)）。\n"
                f"{te}\n{tb}"
            ),
        )
    except Exception as e:
        tb = traceback.format_exc()
        raise HTTPException(status_code=500, detail=f"外部模組執行錯誤：{e}\n{tb}")

    # 3) 只回傳 results
    if not isinstance(raw_result, dict) or "results" not in raw_result:
        raise HTTPException(status_code=500, detail="外部模組未回傳 'results' 欄位。")

    return {"results": raw_result["results"]}

@app.post("/pipeline/run-json-file")
async def run_json_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    僅接受 .json 檔，內容需為『單一病人 dict』；驗證成功後只回 results。
    """
    filename = (file.filename or "").lower()
    if not filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="請上傳 .json 檔案（內容為單一病人 JSON）")

    try:
        raw_bytes = await file.read()
        payload = json.loads(raw_bytes.decode("utf-8"))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"JSON 解析失敗：{e}")

    if isinstance(payload, list):
        raise HTTPException(status_code=400, detail="目前僅支援單一病人 JSON，請勿上傳陣列（list）。")

    # 重用 /pipeline/run-json
    return await run_json(payload)

@app.get("/health")
def health() -> Dict[str, Any]:
    """健康檢查：回傳 OK、欄位規格、允許癌別、外部綁定資訊。"""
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
            "note": "可用環境變數 EXTERNAL_MODULE 覆寫，或自動 fallback 到 canner_registry_api2.*",
        },
        "notes": "本 API 僅回傳 results；請確保外部 run_pipeline 亦回傳 {'results': [...]}。",
    }
