
import os
import json
import time

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.evaluate import AsyncConfig
from deepeval.test_case import LLMTestCase
from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
from deepeval.models import GeminiModel

from src.generator import generate


# Load environment variables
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


# Gemini as the evaluation judge
JUDGE_MODEL = GeminiModel(
    model="gemini-2.5-flash",
    api_key=GEMINI_API_KEY,
    temperature=0
)


def load_goldens(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def run():

    print("\nLoading generator evaluation dataset...")

    goldens = load_goldens(GOLDEN_PATH)

    print(f"Loaded {len(goldens)} test cases.")

    test_cases = []

    # Generate answers without calling the retriever
    for i, golden in enumerate(goldens):

        query = golden["query"]
        context = golden["ideal_context"]

        print(f"\nGenerating answer {i + 1}/{len(goldens)}")
        print(f"Question: {query}")

        answer = generate(
            query=query,
            context=context
        )

        test_case = LLMTestCase(
            input=query,
            actual_output=answer,
            retrieval_context=context
        )

        test_cases.append(test_case)

        print("Answer generated successfully.")

        # Delay to reduce Gemini rate-limit errors
        if i < len(goldens) - 1:
            time.sleep(API_DELAY)

    print("\nAll answers generated.")
    print("Starting DeepEval evaluation...\n")

    # Define evaluation metrics
    metrics = [
        FaithfulnessMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            async_mode=False
        ),

        AnswerRelevancyMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            async_mode=False
        )
    ]

    # Run the actual DeepEval evaluation
    results = evaluate(
        test_cases=test_cases,
        metrics=metrics,
        async_config=AsyncConfig(
            run_async=False
        )
    )

    return results


if __name__ == "__main__":
    run()
