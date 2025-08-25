# canner_registry_api2/model_entry.py
from __future__ import annotations
from typing import List, Dict, Any, Optional
import os, time, re, json

# -------------------- 共用：輸入處理 --------------------
def _extract_list(arg) -> List[Dict[str, Any]]:
    """把輸入統一成 list[dict]。
    - list → 原樣
    - dict 且有 items/payload/data 等 key → 取出裡面的 list
    - 單一 dict → 包裝成 [dict]
    - None → 空 list
    """
    if isinstance(arg, list):
        return arg
    if isinstance(arg, dict):
        for k in ("validated_items", "items", "payload", "data"):
            if k in arg and isinstance(arg[k], list):
                return arg[k]
    return [arg] if arg is not None else []

def _merge_reports_text(reports: List[Dict[str, Any]]) -> str:
    """把多份報告合併成純文字： [Exam_Name 日期] 報告內容，一份一行"""
    parts = []
    for r in reports or []:
        nm = (r.get("Exam_Name") or "").strip()
        dt = (r.get("Exam_Date") or "") or (r.get("ClinicBookDate") or "")
        body = r.get("ReportContent") or ""
        prefix = f"[{nm} {dt}] " if (nm or dt) else ""
        parts.append(prefix + body)
    return "\n".join(parts)

# -------------------- STUB（維持不變） --------------------
def _compute_fake_metrics(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """回傳假結果（全 NA，metrics=0），方便測試 API pipeline 與延遲"""
    n = len(items)
    per_case = []
    for it in items:
        pid = it.get("Patient_ID", "NA")
        per_case.append({
            "Patient_ID": pid,
            "predictions": {
                "CASITE": "NA", "LATERALITY": "NA", "HISTOLOGY": "NA",
                "PATH_T": "NA", "PATH_N": "NA", "PATH_M": "NA", "TSIZE": "NA"
            }
        })
    return {
        "evaluation": {
            "cases": n,
            "micro": {"precision": 0.0, "recall": 0.0, "f1": 0.0},
            "note": "stub metrics for pipeline wiring / latency test"
        },
        "results": per_case,
        "model_version": "stub-0.1"
    }

# -------------------- 規則抽取（real-lite 後援） --------------------
_SIZE_PAT = re.compile(r'(?P<num>\d+(?:\.\d+)?)\s*(?P<unit>mm|cm)\b', re.I)
_PT_PAT = re.compile(r'\bpT(?P<val>[0-4][abc]?)\b', re.I)
_PN_PAT = re.compile(r'\bpN(?P<val>[0-3][abc]?)\b', re.I)
_PM_PAT = re.compile(r'\bpM(?P<val>[01x])\b', re.I)
_LAT_PAT = re.compile(r'\b(left|right|bilateral|both|lt\.?|rt\.?)\b', re.I)
_HISTO_PATS = [
    (re.compile(r'adenocarcinoma', re.I), 'Adenocarcinoma'),
    (re.compile(r'squamous(?:\s+cell)?\s*carcinoma', re.I), 'Squamous cell carcinoma'),
    (re.compile(r'small\s*cell\s*carcinoma', re.I), 'Small cell carcinoma'),
]

def _normalize_size_match(m) -> str:
    """把數字+單位(cm/mm) 統一轉成 <number> mm 字串"""
    num = float(m.group('num'))
    unit = m.group('unit').lower()
    mm = num * (10 if unit == 'cm' else 1)
    mm_val = round(mm, 1)
    if abs(mm_val - int(mm_val)) < 1e-6:
        mm_val = int(mm_val)
    return f"{mm_val} mm"

def _regex_extract(txt: str, cancer_type_hint: str = "") -> Dict[str, str]:
    """從報告文字用 regex / 關鍵字抽取七個欄位
    - TSIZE, PATH_T, PATH_N, PATH_M, LATERALITY, HISTOLOGY, CASITE
    - 抓不到 → 'NA'
    - 用 Cancer_Type 提示補齊 CASITE
    """
    out = {"CASITE": "NA", "LATERALITY": "NA", "HISTOLOGY": "NA",
           "PATH_T": "NA", "PATH_N": "NA", "PATH_M": "NA", "TSIZE": "NA"}
    if not txt:
        return out

    m = _SIZE_PAT.search(txt)
    if m:
        out["TSIZE"] = _normalize_size_match(m)

    for pat, key in [(_PT_PAT, "PATH_T"), (_PN_PAT, "PATH_N"), (_PM_PAT, "PATH_M")]:
        m = pat.search(txt)
        if m:
            out[key] = m.group(0).upper()

    m = _LAT_PAT.search(txt)
    if m:
        val = m.group(1).lower()
        if val.startswith("lt"): out["LATERALITY"] = "Left"
        elif val.startswith("rt"): out["LATERALITY"] = "Right"
        elif val in ("left", "right"): out["LATERALITY"] = val.capitalize()
        else: out["LATERALITY"] = "Bilateral"

    for pat, label in _HISTO_PATS:
        if pat.search(txt):
            out["HISTOLOGY"] = label
            break

    low = txt.lower()
    if "lung" in low or "肺" in low:
        out["CASITE"] = "Lung"
    elif "colon" in low or "大腸" in low or "結腸" in low:
        out["CASITE"] = "Colon"
    elif "breast" in low or "乳" in low:
        out["CASITE"] = "Breast"

    # 如果外部有癌別提示，補強 CASITE
    if out["CASITE"] == "NA" and cancer_type_hint:
        if "lung" in cancer_type_hint.lower(): out["CASITE"] = "Lung"
    return out

def _evaluate_fill_rate(preds: List[Dict[str, str]]) -> Dict[str, Any]:
    """計算填答率：每個欄位多少非 NA，比例是多少"""
    fields = ["CASITE", "LATERALITY", "HISTOLOGY", "PATH_T", "PATH_N", "PATH_M", "TSIZE"]
    total = len(preds)
    filled = {f: sum(1 for p in preds if p.get(f) and p.get(f) != "NA") for f in fields}
    rates = {f: (filled[f] / total if total else 0.0) for f in fields}
    return {"cases": total, "fill_counts": filled, "fill_rates": {k: round(v, 3) for k, v in rates.items()},
            "note": "coverage-only metrics (no ground truth provided)"}

# -------------------- LlamaIndex LLM 抽取（路徑 A） --------------------
def _pick_llm() -> Optional[Any]:
    """
    依環境自動選 LLM：
    1) 有 OPENAI_API_KEY → OpenAI (llama-index-llms-openai)
    2) 否則嘗試 HuggingFace 本地模型（需 llama-index-llms-huggingface）
    3) 都沒有 → 回 None（會回退規則抽取）
    """
    # 1) OpenAI
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            from llama_index.llms.openai import OpenAI as OpenAILLM
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            return OpenAILLM(model=model)  # 金鑰由環境變數使用
    except Exception as e:
        # 保持靜默，讓流程可以嘗試 HF 或規則
        pass

    # 2) HuggingFace 本地（需額外安裝：pip install llama-index-llms-huggingface）
    try:
        from llama_index.llms.huggingface import HuggingFaceLLM
        model_name = os.getenv("HF_LOCAL_MODEL", "google/flan-t5-small")
        # CPU 友善設定
        return HuggingFaceLLM(model_name=model_name, tokenizer_name=model_name, max_new_tokens=256, device="cpu")
    except Exception:
        return None

_JSON_FENCE = re.compile(r'\{.*\}', re.S)

def _postfix_normalize(d: Dict[str, Any]) -> Dict[str, str]:
    """統一 LLM 回傳：
    - PATH_* 大寫 P 開頭
    - TSIZE 統一成 mm
    - LATERALITY 標準化 Left/Right/Bilateral/NA
    - 缺值補 NA
    """
    out = {"CASITE": "NA", "LATERALITY": "NA", "HISTOLOGY": "NA",
           "PATH_T": "NA", "PATH_N": "NA", "PATH_M": "NA", "TSIZE": "NA"}
    out.update({k: (str(v) if v is not None else "NA") for k, v in d.items() if k in out})

    for k in ("PATH_T", "PATH_N", "PATH_M"):
        if out[k] and out[k] != "NA":
            out[k] = out[k].upper().replace(" ", "")
            if not out[k].startswith("P"):
                out[k] = "P" + out[k]

    # TSIZE 統一 mm
    val = out["TSIZE"]
    if val and val != "NA":
        m = _SIZE_PAT.search(val)
        if m:
            out["TSIZE"] = _normalize_size_match(m)
        else:
            # 若只回數字（假設是 mm）
            try:
                num = float(re.findall(r'\d+(?:\.\d+)?', val)[0])
                out["TSIZE"] = f"{int(num) if num.is_integer() else round(num,1)} mm"
            except Exception:
                out["TSIZE"] = "NA"

    # LATERALITY 標準化
    lat = out["LATERALITY"].lower()
    if lat.startswith("lt"): out["LATERALITY"] = "Left"
    elif lat.startswith("rt"): out["LATERALITY"] = "Right"
    elif lat in ("left", "right"): out["LATERALITY"] = out["LATERALITY"].capitalize()
    elif lat in ("bilateral", "both"): out["LATERALITY"] = "Bilateral"
    else:
        if out["LATERALITY"].strip().lower() not in ("left","right","bilateral","both"):
            out["LATERALITY"] = "NA"

    return out

def _llm_extract(txt: str, cancer_type_hint: str, llm) -> Optional[Dict[str, str]]:
    """呼叫 LLM 抽 JSON，出錯 → None
    - 控制字數
    - system prompt 嚴格要求 JSON
    - 抽 JSON 區塊後 loads
    - 正規化
    """
    if llm is None or not txt:
        return None

    # 控長度，避免超上下文
    max_chars = int(os.getenv("LLM_MAX_CHARS", "6000"))
    text = txt[:max_chars]

    system = (
        "You are an information extraction assistant for a cancer registry. "
        "Read the report and RETURN STRICT JSON ONLY with the following keys: "
        'CASITE,LATERALITY,HISTOLOGY,PATH_T,PATH_N,PATH_M,TSIZE. '
        "Rules: (1) If a field is missing, put 'NA'. "
        "(2) PATH_T/PATH_N/PATH_M must be uppercase like 'PT2A','PN1','PM0'. "
        "(3) TSIZE must be in millimeters, format '<number> mm' (convert from cm if needed). "
        "Do not add comments or prose outside the JSON."
    )
    user = f"""Cancer_Type hint: {cancer_type_hint or 'NA'}
Report:
{text}
JSON:"""

    try:
        # llama-index llm 統一用 .complete()
        resp = llm.complete(system + "\n" + user)
        raw = (getattr(resp, "text", None) or str(resp)).strip()
        # 嘗試抽 JSON 區塊
        m = _JSON_FENCE.search(raw)
        cand = m.group(0) if m else raw
        data = json.loads(cand)
        return _postfix_normalize(data)
    except Exception:
        return None

def _run_real_llm_pipeline(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """跑 LLM pipeline：
    - 對每個病例：先 LLM → 失敗規則
    - 統計填答率
    - 回傳 evaluation+results+model_version+mode
    """
    llm = _pick_llm()
    per_case = []
    for it in items:
        pid = it.get("Patient_ID", "NA")
        txt = _merge_reports_text(it.get("Reports") or [])
        ctype = (it.get("Cancer_Type") or "")
        # 先試 LLM，失敗再規則
        preds = _llm_extract(txt, ctype, llm) or _regex_extract(txt, ctype)
        per_case.append({"Patient_ID": pid, "predictions": preds})
    eval_summary = _evaluate_fill_rate([c["predictions"] for c in per_case])
    mode = "real-llm" if llm is not None else "real-lite"
    return {"evaluation": eval_summary, "results": per_case,
            "model_version": ("openai-or-hf-0.1" if llm else "rule-lite-0.1"),
            "mode": mode}

# -------------------- 對外入口 --------------------
def run_pipeline(*args, **kwargs) -> Dict[str, Any]:
    """統一入口：
    - MODEL_STUB=1（預設）→ 假結果
    - MODEL_STUB=0 → 先 LLM，失敗回規則
    - 加 latency_sec，回傳 dict
    """
    USE_STUB = os.getenv("MODEL_STUB", "1") != "0"
    items = _extract_list(args[0]) if args else _extract_list(kwargs)

    t0 = time.time()
    if USE_STUB:
        out = _compute_fake_metrics(items)
        out["latency_sec"] = round(time.time() - t0, 4)
        out["mode"] = "stub"
        return out

    out = _run_real_llm_pipeline(items)
    out["latency_sec"] = round(time.time() - t0, 4)
    return out
