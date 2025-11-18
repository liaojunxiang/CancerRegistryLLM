
import sys
import os
from typing import Dict, Tuple

# Add the project root to the Python path to allow importing from 'utils' and 'prompt'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.model import LLMModel
from llama_index.postprocessor.flag_embedding_reranker import FlagEmbeddingReranker
from core_logic import get_prompt_module

# Global cache for models
_LlmModel_cache: LLMModel | None = None
_Reranker_cache: FlagEmbeddingReranker | None = None

def get_models(
    task_name: str,
    cancer_type: str,
    model_name: str,
    reranker_model: str,
    use_cot: bool,
    use_reranker: bool,
    top_k: int,
) -> Tuple[LLMModel, FlagEmbeddingReranker | None]:
    """
    Retrieves models from the cache or initializes them if not present.
    """
    global _LlmModel_cache, _Reranker_cache  # 宣告使用全域變數
    
    # 1. Get the specific system prompt for the task
    prompt_module = get_prompt_module(task_name, cancer_type)
    system_prompt = prompt_module.getSystemPromptCOT() if use_cot else prompt_module.getSystemPrompt()

    # 2. Initialize models if cache is empty
    if _LlmModel_cache is None:
        print(f"--- Initializing LLM Model for the first time ---")
        _LlmModel_cache = LLMModel(model_name, reranker_model, system_prompt)
    else:
        # Update system prompt for existing model
        print(f"--- Updating System Prompt for task: {task_name} ---")
        _LlmModel_cache.update_system_prompt(system_prompt)
    
    # 3. Initialize reranker if needed and not cached
    if use_reranker and _Reranker_cache is None:
        print(f"--- Initializing Reranker Model ---")
        _Reranker_cache = FlagEmbeddingReranker(top_n=top_k, model=reranker_model)
    
    return _LlmModel_cache, _Reranker_cache
