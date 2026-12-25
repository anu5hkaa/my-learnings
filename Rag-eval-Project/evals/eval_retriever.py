"""
evals/eval_retriever.py: evaluate the RETRIEVER.

Run from the project root:
    uv run python -m evals.eval_retriever
"""

import os
import json

from dotenv import load_dotenv

from deepeval import evaluate
from deepeval.evaluate import AsyncConfig, ErrorConfig, CacheConfig
from deepeval.models import GeminiModel
from deepeval.test_case import LLMTestCase
from deepeval.metrics import ContextualRecallMetric, ContextualPrecisionMetric

from src.reranker import RerankingRetriever

load_dotenv()

GOLDEN_PATH = "goldens/retriever_golden.json"
JUDGE_MODEL = "gemini-3.5-flash-lite"
THRESHOLD = 0.7

# Gemini judge (use the same key name that is in your .env)
judge = GeminiModel(model=JUDGE_MODEL, api_key=os.getenv("GEMINI_API_KEY"))


# 1. LOAD the golden set: the fixed, human-written truth
with open(GOLDEN_PATH) as f:
    goldens = json.load(f)


# 2. RUN THE RETRIEVER on each question, build one test case per golden
retriever = RerankingRetriever()

test_cases = []

for g in goldens:
    retrieved = retriever.invoke(g["query"])
    retrieval_context = [doc.page_content for doc in retrieved]

    test_cases.append(
        LLMTestCase(
            input=g["query"],
            expected_output=g["ideal_answer"],
            retrieval_context=retrieval_context,
            actual_output="(generator not evaluated in this run)",
        )
    )


# 3. THE METRICS: recall (did we miss anything?) and precision (ranked well?)
metrics = [
    ContextualRecallMetric(threshold=THRESHOLD, model=judge, include_reason=True),
    ContextualPrecisionMetric(threshold=THRESHOLD, model=judge, include_reason=True),
]


# 4. EVALUATE
evaluate(
    test_cases=test_cases,
    metrics=metrics,
    async_config=AsyncConfig(max_concurrent=2, throttle_value=5),  # gentle on free tier
    error_config=ErrorConfig(ignore_errors=True),   # one 503 doesn't kill the run
    cache_config=CacheConfig(write_cache=False),    # NEW: skip the disk cache that crashed
    hyperparameters={
        "retriever": "reranked",
        "embedding_model": "text-embedding-3-small",   # write the real one from src/
        "chunk_size": 1000,
        "chunk_overlap": 150,
        "top_k": 5,
        "judge_model": JUDGE_MODEL,
        "golden_set": GOLDEN_PATH,
    },
)