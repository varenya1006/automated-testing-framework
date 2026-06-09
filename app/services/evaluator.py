import logging
import time
from typing import Dict, List

from sentence_transformers import SentenceTransformer, util

logger = logging.getLogger("testing_framework")


class SemanticEvaluator:
    """Singleton semantic similarity evaluator using Sentence-Transformers."""

    _instance = None
    _model: SentenceTransformer = None
    _model_name: str = None

    def __new__(cls, model_name: str = "all-MiniLM-L6-v2"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._model_name = model_name
            logger.info(f"Loading semantic model: {model_name}")
            cls._model = SentenceTransformer(model_name)
            logger.info("Model loaded successfully")
        return cls._instance

    @property
    def model_name(self) -> str:
        return self._model_name

    def evaluate(self, expected: str, actual: str, threshold: float = 0.75) -> Dict:
        start = time.perf_counter()

        embeddings = self._model.encode(
            [expected, actual],
            convert_to_tensor=True,
            show_progress_bar=False,
        )
        similarity = float(util.pytorch_cos_sim(embeddings[0], embeddings[1])[0][0])
        execution_time_ms = int((time.perf_counter() - start) * 1000)

        return {
            "similarity_score": round(similarity, 4),
            "passed": similarity >= threshold,
            "threshold": threshold,
            "execution_time_ms": execution_time_ms,
        }

    def batch_evaluate(self, test_cases: List[Dict], threshold: float = 0.75) -> List[Dict]:
        results = []
        for case in test_cases:
            result = self.evaluate(
                case["expected_output"],
                case["actual_output"],
                threshold,
            )
            result["test_case_id"] = case.get("id")
            result["test_case_name"] = case.get("name")
            results.append(result)
        return results
