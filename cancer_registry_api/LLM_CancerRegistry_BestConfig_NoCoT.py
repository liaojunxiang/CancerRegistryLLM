from __future__ import annotations

import os
#import re
import regex as re
import json
import math
import copy
import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set, Tuple

import requests

logger = logging.getLogger(__name__)
if not logger.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

# ======================
# Document 類（若沒安裝 LlamaIndex 也可用 shim）
# ======================
_USING_SHIM_DOCUMENT = False
try:
    from llama_index.core import Document
except Exception:
    @dataclass
    class Document:
        text: str
        metadata: Dict[str, Any]
    _USING_SHIM_DOCUMENT = True

__all__ = ["run_pipeline"]

# =======================
# 前處理與基本設定
# =======================

DEFAULT_ALLOWED_REPORT_TYPES: Set[int] = {1, 2, 3, 4}

EXCLUDE_LINE_PATTERNS: List[str] = [
    r"^\s*Signed by[:\s].*$",
    r"^\s*Dictated by[:\s].*$",
    r"^\s*Electronically signed.*$",
    r"^\s*Report generated.*$",
    r"^\s*Please note[:\s].*$",
    r"^\s*This report was generated.*$",
    r"^\s*Confidentiality notice.*$",
]

INVISIBLE_CHARS_RE = re.compile(r"[\u200B-\u200D\uFEFF]")
COLLAPSE_BLANKS_RE = re.compile(r"\n{3,}")

#保證如果環境變數不存在或是空值，就會回傳一個安全的預設值
def _env(name: str, default: str) -> str:
    v = os.getenv(name)
    return v if v is not None and str(v).strip() != "" else default

# Ollama 與流程參數
OLLAMA_BASE = _env("OLLAMA_BASE", "http://127.0.0.1:11434")#可改連到遠端伺服器
OLLAMA_LLM = _env("OLLAMA_LLM", "llama2:7b-chat")#聊天模型（用來跑查詢 → 產生 JSON 回答）
OLLAMA_EMBED_MODEL = _env("OLLAMA_EMBED_MODEL", "nomic-embed-text")#embedding 模型（用來把 Document.text / query 轉成向量）
TOP_K = int(os.getenv("TOP_K", "4"))
MAX_CHARS_PER_DOC = int(os.getenv("MAX_CHARS_PER_DOC", "2000"))
REFLECTION_TRIES = int(os.getenv("REFLECTION_TRIES", "3"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "60"))
TASK_CONFIG_PATH_DEFAULTS = [
    _env("TASK_CONFIG_PATH", "./tasks_config.json"),      # 工作目錄
    os.path.join(os.path.dirname(__file__), "tasks_config.json"),  # 模組同層
]

# System prompt 基底（會與每個任務的 schema 組合）
SYSTEM_PROMPT_BASE = (
    "你是一個癌症登記輔助的資訊擷取助手。"
    "請嚴格遵守：只輸出「一個且唯一的一個」JSON 物件，不要有任何多餘文字、解釋或 Markdown。"
    "若無法從提供的內容中判定，請將該欄位填寫為 \"NA\"。"
    "所有非數值代碼（如 TNM、ICD-O-3）一律以字串回傳。"
    "禁止產生臆測或醫療建議。"
)

# =======================
# 工具：載入外部任務設定（JSON）
# =======================

def _load_task_configs() -> List[Dict[str, Any]]:
    """依序嘗試 TASK_CONFIG_PATH_DEFAULTS 的路徑，讀取 JSON 格式設定。"""
    paths_tried: List[str] = []
    for path in TASK_CONFIG_PATH_DEFAULTS:
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("tasks_config.json 須為 list[dict]")
            # 基本驗證
            for i, t in enumerate(data):
                for key in ("name", "query", "output_schema", "required_keys"):
                    if key not in t:
                        raise ValueError(f"第 {i} 個任務缺少必要欄位：{key}")
                if not isinstance(t["output_schema"], dict):
                    raise ValueError(f"任務 {t.get('name')} 的 output_schema 需為物件")
                if not isinstance(t["required_keys"], list):
                    raise ValueError(f"任務 {t.get('name')} 的 required_keys 需為陣列")
            logger.info("已載入任務設定：%s", path)
            return data
        except FileNotFoundError:
            paths_tried.append(path)
            continue
        except Exception as e:
            raise RuntimeError(f"讀取任務設定失敗：{path} → {e}")
    raise FileNotFoundError(f"找不到 tasks_config.json。已嘗試路徑：{paths_tried}；可用環境變數 TASK_CONFIG_PATH 指定。")

# =======================
# 內容正規化與 Documents 構建
# =======================

#轉成乾淨的字串
def _coalesce_str(v: Optional[str], default: str = "NA") -> str:
    if v is None:
        return default
    s = str(v).strip()
    return s if s else default

#讀取LLM_ALLOWED_REPORT_TYPES預設的值
def _parse_allowed_types_env() -> Set[int]:
    raw = os.getenv("LLM_ALLOWED_REPORT_TYPES", "").strip()
    if not raw:
        return set(DEFAULT_ALLOWED_REPORT_TYPES)
    out: Set[int] = set()
    for tok in raw.split(","):
        tok = tok.strip()
        if not tok:
            continue
        try:
            out.add(int(tok))
        except ValueError:
            logger.warning("忽略無法轉整數的 Report_Type: %r", tok)
    return out or set(DEFAULT_ALLOWED_REPORT_TYPES)

#過濾report_type
def _filter_reports_by_type(reports: List[Dict[str, Any]], allowed_types: Set[int]) -> List[Dict[str, Any]]:
    kept: List[Dict[str, Any]] = []
    for rep in reports:
        try:
            rtype_int = int(rep.get("Report_Type")) if rep.get("Report_Type") is not None else None
        except Exception:
            rtype_int = None
        if rtype_int in allowed_types:
            kept.append(rep)
    return kept

#把輸入文字中「符合特定雜訊樣式 (patterns)」的行整個過濾掉，只留下乾淨的行。
def _drop_noise_lines(text: str, patterns: List[str]) -> str:
    lines = text.splitlines()
    cleaned: List[str] = []
    for ln in lines:
        if any(re.search(p, ln, flags=re.IGNORECASE) for p in patterns):
            continue
        cleaned.append(ln)
    return "\n".join(cleaned)

#做正規化處理（去除雜訊行、隱形字元、壓縮空白行）
def _normalize_report_content(text: str) -> str:
    if text is None:
        return ""
    s = text.replace("\r\n", "\n").replace("\r", "\n")
    s = INVISIBLE_CHARS_RE.sub("", s)
    s = _drop_noise_lines(s, EXCLUDE_LINE_PATTERNS)
    s = s.strip()
    s = COLLAPSE_BLANKS_RE.sub("\n\n", s)
    return s

#統一格式，方便做 embedding 建索引 和 LLM 輸入
def _build_document_text(exam_name: str, report_content: str, exam_date: str) -> str:
    parts = [
        f"[Exam_Name] {exam_name}",
        "[ReportContent]",
        report_content if report_content else "NA",
        f"[Exam_Date] {exam_date}",
    ]
    return "\n".join(parts)

#將正規化後的東西轉成Document(text=..., metadata=...)
def _to_documents(patient_id: str, reports: List[Dict[str, Any]]) -> List[Document]:
    docs: List[Document] = []
    for rep in reports:
        exam_name = _coalesce_str(rep.get("Exam_Name"))
        exam_date = _coalesce_str(rep.get("Exam_Date"))
        report_id = _coalesce_str(rep.get("Report_ID"))
        report_type = rep.get("Report_Type")
        try:
            report_type = int(report_type) if report_type is not None else None
        except Exception:
            pass
        normalized_content = _normalize_report_content(rep.get("ReportContent") or "")
        text = _build_document_text(exam_name, normalized_content, exam_date)
        metadata = {
            "patient_id": patient_id,
            "report_id": report_id,
            "report_type": report_type,
            "report_date": exam_date,
        }
        docs.append(Document(text=text, metadata=metadata))
    return docs

# =======================
# 自建向量索引（Ollama Embeddings）
# =======================
#把所有文字轉成向量
def _ollama_embeddings(texts: List[str]) -> List[List[float]]:
    url = f"{OLLAMA_BASE}/api/embeddings"
    out: List[List[float]] = []
    for t in texts:
        payload = {"model": OLLAMA_EMBED_MODEL, "prompt": t}
        r = requests.post(url, json=payload, timeout=TIMEOUT)
        r.raise_for_status()
        data = r.json()
        vec = data.get("embedding") or data.get("embeddings") or data.get("data", [{}])[0].get("embedding")
        if vec is None:
            raise RuntimeError(f"Ollama embeddings 回傳格式異常: {data}")
        out.append(vec)
    return out

#計算相似度
def _cosine(a: List[float], b: List[float]) -> float:
    s = 0.0
    na = 0.0
    nb = 0.0
    for x, y in zip(a, b):
        s += x * y
        na += x * x
        nb += y * y
    if na <= 0 or nb <= 0:
        return 0.0
    return s / (math.sqrt(na) * math.sqrt(nb))


@dataclass
class IndexedDoc:
    doc: Document
    vector: List[float]

#建索引
class SimpleVectorIndex:
    def __init__(self, docs: List[Document]):
        self.docs = docs
        self.index: List[IndexedDoc] = []
        if docs:
            logger.info("開始為 %d 篇 Document 建立向量", len(docs))
            vecs = _ollama_embeddings([d.text for d in docs])
            self.index = [IndexedDoc(doc=d, vector=v) for d, v in zip(docs, vecs)]
            logger.info("完成向量化")
#搜尋
    def search(self, query: str, top_k: int = 4) -> List[Document]:
        if not self.index:
            return []
        qv = _ollama_embeddings([query])[0]
        scored: List[Tuple[float, Document]] = []
        for item in self.index:
            score = _cosine(qv, item.vector)
            scored.append((score, item.doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [d for _, d in scored[:max(1, top_k)]]

# =======================
# 後處理與反思
# =======================

THINK_RE = re.compile(r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE)
#JSON_OBJ_RE = re.compile(r"\{(?:[^{}]|(?R))*\}", flags=re.DOTALL)

#把 LLM 輸出裡 <think> ... </think> 的內容整個去掉
def _strip_think(s: str) -> str:
    return THINK_RE.sub("", s)

#LLM 回覆的文字裡，安全地擷取出「唯一一個 JSON 物件」並轉成 Python dict。
# def _extract_single_json(s: str) -> Optional[Dict[str, Any]]:
#     s = s.strip()
#     s = _strip_think(s)
#     m = JSON_OBJ_RE.search(s)
#     if not m:
#         return None
#     fragment = m.group(0)
#     try:
#         obj = json.loads(fragment)
#         if isinstance(obj, dict):
#             return obj
#     except Exception:
#         return None
#     return None
def _extract_single_json(s: str) -> Optional[Dict[str, Any]]:
    s = (s or "").strip()
    s = _strip_think(s)

    start = s.find("{")
    if start == -1:
        return None

    depth = 0
    in_str = False
    esc = False

    for i in range(start, len(s)):
        ch = s[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    fragment = s[start : i + 1]
                    try:
                        obj = json.loads(fragment)
                        if isinstance(obj, dict):
                            return obj
                    except Exception:
                        return None
                    break

    return None


#把 LLM 回傳的 JSON 結果「清理、補值、轉字串」後，輸出一個格式一致的 dict。
def _normalize_answer(obj: Dict[str, Any], required_keys: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k in required_keys:
        v = obj.get(k, "NA")
        if v is None or (isinstance(v, str) and v.strip() == ""):
            v = "NA"
        elif isinstance(v, (int, float)):
            v = str(v)
        out[k] = v
    return out

#呼叫 Ollama 的 Chat API
def _ollama_chat(system: str, user: str) -> str:
    url = f"{OLLAMA_BASE}/api/chat"
    payload = {
        "model": OLLAMA_LLM,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"temperature": TEMPERATURE},
    }
    r = requests.post(url, json=payload, timeout=TIMEOUT)
    r.raise_for_status()
    data = r.json()
    if "message" in data and "content" in data["message"]:
        return data["message"]["content"]
    if "messages" in data and data["messages"]:
        return data["messages"][-1].get("content", "")
    return ""

#system_prompt（含 JSON schema、只能回一個 JSON 等規則）
def _build_system_prompt(task_cfg: Dict[str, Any]) -> str:
    schema_lines = [f'- "{k}": {v}' for k, v in task_cfg["output_schema"].items()]
    schema_block = "\n".join(schema_lines)
    return (
        f"{SYSTEM_PROMPT_BASE}\n\n"
        "你必須依下列 JSON schema（鍵名固定）輸出：\n"
        f"{schema_block}\n\n"
        "注意：輸出中「僅能出現上述鍵名」，不得新增其他鍵。"
    )

# user_prompt（把 ctx_docs 內容貼進去＋任務說明）
def _build_user_prompt(context_docs: List[Document], task_cfg: Dict[str, Any]) -> str:
    ctx_parts: List[str] = []
    for d in context_docs:
        chunk = d.text[:MAX_CHARS_PER_DOC]
        ctx_parts.append(f"<<CONTEXT>>\n{chunk}\n<<END>>")
    context = "\n\n".join(ctx_parts) if ctx_parts else "（無可用內容）"
    query = task_cfg["query"]
    keywords = task_cfg.get("keywords", "")
    required = ", ".join(task_cfg["required_keys"])
    return (
        "請僅使用以下提供的病歷內容回答任務。若內容不足則填 'NA'。\n\n"
        f"{context}\n\n"
        "[任務說明]\n"
        f"{query}\n\n"
        "[必填鍵名]\n"
        f"{required}\n\n"
        "[附註關鍵詞（可用於理解語境）]\n"
        f"{keywords}\n\n"
        "請直接輸出「唯一一個」JSON 物件。"
    )

#system_prompt + user_prompt 反思
def _reflect_until_json(context_docs: List[Document], task_cfg: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    sys_prompt = _build_system_prompt(task_cfg)
    user_prompt = _build_user_prompt(context_docs, task_cfg)
    required = task_cfg["required_keys"]
    tries = max(1, REFLECTION_TRIES)#3
    last_raw = ""
    for attempt in range(1, tries + 1):
        raw = _ollama_chat(sys_prompt, user_prompt if attempt == 1 else f"{user_prompt}\n\n[上一次的錯誤輸出]\n{last_raw}\n請嚴格輸出『唯一一個』JSON。")
        last_raw = raw
        obj = _extract_single_json(raw)
        if obj is not None:
            norm = _normalize_answer(obj, required)
            return norm, {"raw": raw, "attempts": attempt, "ok": True}
    norm = {k: "NA" for k in required}
    return norm, {"raw": last_raw, "attempts": tries, "ok": False}

# =======================
# 主流程：run_pipeline（app.py 會呼叫）
# =======================

def run_pipeline(item: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(item, dict):
        raise TypeError("run_pipeline 需要 dict（AnalyzeReportsIn.model_dump() 的結果）")

    # 讀入任務設定（每次呼叫都重新讀，便於熱更新設定檔）
    TASK_CONFIGS = _load_task_configs()
    #取病人 ID 與報告陣列
    patient_id = _coalesce_str(item.get("Patient_ID"))
    reports: List[Dict[str, Any]] = item.get("Reports") or []
    if not isinstance(reports, list):
        raise ValueError("item['Reports'] 必須是 list")

    # (1)-(2) 過濾 + 正規化
    allowed_types = _parse_allowed_types_env()
    kept = _filter_reports_by_type(reports, allowed_types)
    normalized_reports: List[Dict[str, Any]] = []
    for rep in kept:
        normalized_reports.append({
            "Report_ID": rep.get("Report_ID"),
            "Appointment_ID": rep.get("Appointment_ID"),
            "Report_Type": rep.get("Report_Type"),
            "Exam_Name": rep.get("Exam_Name"),
            "Exam_Date": rep.get("Exam_Date"),
            "ReportContent": _normalize_report_content(rep.get("ReportContent") or ""),
        })

    # (3) 轉 Document
    documents = _to_documents(patient_id, normalized_reports)

    # 無文件 → 回傳全 NA
    if not documents:
        empty_result = {
            "Patient_ID": patient_id,
            "CASITE": "NA",
            "LATERALITY": "NA",
            "HISTOLOGY": "NA",
            "PT": "NA",
            "PN": "NA",
            "PM": "NA",
            "TSIZE": "NA",
            "NODE_EXAMINED": "NA",
            "NODE_POSITIVE": "NA",
        }
        return {
            "results": [empty_result],
            #除錯用
            # "intermediate": {
            #     "using_document_shim": _USING_SHIM_DOCUMENT,
            #     "patient_id": patient_id,
            #     "total_reports_in": len(reports),
            #     "reports_kept_after_filter": 0,
            #     "allowed_types": sorted(list(allowed_types)),
            #     "documents_preview": [],
            #     "no_docs_reason": "沒有符合類型的報告",
            # },
        }

    # (4) 建索引
    index = SimpleVectorIndex(documents)

    field_results: Dict[str, str] = {}
    debug_traces: Dict[str, Any] = {}

    # (5)-(7) 任務循環
    for task_cfg in TASK_CONFIGS:
        if task_cfg.get("enabled") is False:
            continue
        query_for_retrieval = f"{task_cfg['name']} | {task_cfg.get('keywords','')} | {task_cfg['query']}"
        ctx_docs = index.search(query_for_retrieval, top_k=TOP_K)
        norm_answer, trace = _reflect_until_json(ctx_docs, task_cfg)
        debug_traces[task_cfg["name"]] = trace
        for k in task_cfg["required_keys"]:
            field_results[k] = norm_answer.get(k, "NA")

    result_obj = {
        "Patient_ID": patient_id,
        "CASITE": field_results.get("CASITE", "NA"),
        "LATERALITY": field_results.get("LATERALITY", "NA"),
        "HISTOLOGY": field_results.get("HISTOLOGY", "NA"),
        "PT": field_results.get("PT", "NA"),
        "PN": field_results.get("PN", "NA"),
        "PM": field_results.get("PM", "NA"),
        "TSIZE": field_results.get("TSIZE", "NA"),
        "NODE_EXAMINED": field_results.get("NODE_EXAMINED", "NA"),
        "NODE_POSITIVE": field_results.get("NODE_POSITIVE", "NA"),
    }

    return {
        "results": [result_obj],
        # "intermediate": {
        #     "using_document_shim": _USING_SHIM_DOCUMENT,
        #     "patient_id": patient_id,
        #     "total_reports_in": len(reports),
        #     "reports_kept_after_filter": len(normalized_reports),
        #     "allowed_types": sorted(list(allowed_types)),
        #     "documents_preview": [
        #         {
        #             "text_head": (doc.text[:200] + ("..." if len(doc.text) > 200 else "")),
        #             "metadata": doc.metadata,
        #         } for doc in documents
        #     ],
        #     "retrieval_top_k": TOP_K,
        #     "llm": OLLAMA_LLM,
        #     "embed_model": OLLAMA_EMBED_MODEL,
        #     "traces": debug_traces,
        #     "task_config_path_used": TASK_CONFIG_PATH_DEFAULTS,
        #     "tasks": [cfg["name"] for cfg in TASK_CONFIGS if cfg.get("enabled", True)],
        # },
    }