
import os
import json
import time

from dotenv import load_dotenv

from deepeval import evaluate
from deepeval.evaluate import AsyncConfig
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualRelevancyMetric,
)
from deepeval.models import GeminiModel

from src.rag_pipeline import RagPipeline

load_dotenv()

GOLDEN_PATH = "goldens/faithfullness_dataset.json"
THRESHOLD = 0.7
API_DELAY = 5

# Gemini API key
GEMINI_API_KEY = (
    os.getenv("GOOGLE_API_KEY")
    or os.getenv("GEMINI_API_KEY")
)

if not GEMINI_API_KEY:
    raise ValueError(
        "Gemini API key not found. "
        "Add GOOGLE_API_KEY or GEMINI_API_KEY to your .env file."
    )

# Gemini evaluation judge
JUDGE_MODEL = GeminiModel(
    model="gemini-2.5-flash",
    api_key=GEMINI_API_KEY,
    temperature=0
)

# Load dataset without evals.harness
def load_goldens(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

# Print aggregate metric results
def summarize_by_metric(result):

    summary = {}

    for test_result in result.test_results:

        for metric_data in test_result.metrics_data or []:

            metric_name = metric_data.name

            if metric_name not in summary:
                summary[metric_name] = {
                    "scores": [],
                    "passed": 0,
                    "failed": 0,
                }

            score = metric_data.score
            threshold = metric_data.threshold

            if score is not None:
                summary[metric_name]["scores"].append(score)

                if score >= threshold:
                    summary[metric_name]["passed"] += 1
                else:
                    summary[metric_name]["failed"] += 1

    return summary

def print_summary(name, summary):

    print("\n")
    print("=" * 75)
    print(f"              {name.upper()} - AGGREGATE METRICS")
    print("=" * 75)

    print(
        f"{'Metric':<28}"
        f"{'Average Score':<18}"
        f"{'Pass Rate':<15}"
        f"{'Total':<10}"
    )

    print("-" * 75)

    for metric_name, data in summary.items():

        scores = data["scores"]
        total = len(scores)

        if total == 0:
            continue

        average_score = sum(scores) / total
        pass_rate = (data["passed"] / total) * 100

        print(
            f"{metric_name:<28}"
            f"{average_score:<18.2f}"
            f"{pass_rate:<15.2f}%"
            f"{total:<10}"
        )

    print("=" * 75)

    total_passed = sum(
        data["passed"] for data in summary.values()
    )

    total_failed = sum(
        data["failed"] for data in summary.values()
    )

    print(f"\nTotal metric evaluations passed: {total_passed}")
    print(f"Total metric evaluations failed: {total_failed}")
    print("\nEvaluation completed!")

def run(rag):

    # 1. Load dataset
    goldens = load_goldens(GOLDEN_PATH)

    print(f"\nLoaded {len(goldens)} test cases.")

    test_cases = []

    # 2. Run complete RAG pipeline
    for i, golden in enumerate(goldens):

        query = golden["query"]

        print(f"\nEvaluating test case {i + 1}/{len(goldens)}")
        print(f"Question: {query}")

        result = rag.invoke(query)

        test_cases.append(
            LLMTestCase(
                input=query,
                actual_output=result["answer"],
                retrieval_context=result["context"],
            )
        )

        print("RAG pipeline completed.")

        if i < len(goldens) - 1:
            time.sleep(API_DELAY)

    print("\nAll test cases generated.")
    print("Starting DeepEval evaluation...\n")

    # 3. Define the three RAG evaluation metrics
    metrics = [
        ContextualRelevancyMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
        ),

        FaithfulnessMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
        ),

        AnswerRelevancyMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
        ),
    ]

    # 4. Run DeepEval
    evaluation_result = evaluate(
        test_cases=test_cases,
        metrics=metrics,
        async_config=AsyncConfig(
            run_async=False
        ),
    )

    # 5. Aggregate results
    summary = summarize_by_metric(evaluation_result)

    # 6. Print aggregate report
    print_summary("rag_pipeline", summary)

    return evaluation_result

def run_local():
    rag = RagPipeline()
    return run(rag)

if __name__ == "__main__":
    run_local()