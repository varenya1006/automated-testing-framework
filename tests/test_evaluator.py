"""Unit tests for SemanticEvaluator — no DB or Flask context required."""
import pytest

from app.services.evaluator import SemanticEvaluator


@pytest.fixture(scope="module")
def evaluator():
    return SemanticEvaluator()


def test_model_name_property(evaluator):
    assert evaluator.model_name == "all-MiniLM-L6-v2"


def test_identical_strings_score_near_one(evaluator):
    result = evaluator.evaluate("Hello world", "Hello world")
    assert result["similarity_score"] == pytest.approx(1.0, abs=0.01)
    assert result["passed"] is True


def test_dissimilar_strings_fail_high_threshold(evaluator):
    result = evaluator.evaluate(
        "The sky is blue today",
        "Python is a programming language",
        threshold=0.9,
    )
    assert result["similarity_score"] < 0.9
    assert result["passed"] is False


def test_close_paraphrase_passes_default_threshold(evaluator):
    result = evaluator.evaluate(
        "Hello! How can I help you today?",
        "Hello! How may I assist you today?",
        threshold=0.75,
    )
    assert result["passed"] is True
    assert result["similarity_score"] >= 0.75


def test_result_has_required_keys(evaluator):
    result = evaluator.evaluate("test input", "test input")
    assert {"similarity_score", "passed", "threshold", "execution_time_ms"} <= result.keys()


def test_score_is_in_valid_range(evaluator):
    result = evaluator.evaluate("foo", "bar")
    assert 0.0 <= result["similarity_score"] <= 1.0


def test_execution_time_is_positive_int(evaluator):
    result = evaluator.evaluate("hello", "world")
    assert isinstance(result["execution_time_ms"], int)
    assert result["execution_time_ms"] >= 0


def test_batch_evaluate_length(evaluator):
    cases = [
        {"id": "1", "name": "Case 1", "expected_output": "Hello", "actual_output": "Hello"},
        {"id": "2", "name": "Case 2", "expected_output": "Hi there", "actual_output": "Hey there"},
    ]
    results = evaluator.batch_evaluate(cases, threshold=0.75)
    assert len(results) == 2


def test_batch_evaluate_ids(evaluator):
    cases = [
        {"id": "abc", "name": "X", "expected_output": "a", "actual_output": "a"},
    ]
    results = evaluator.batch_evaluate(cases)
    assert results[0]["test_case_id"] == "abc"
    assert results[0]["test_case_name"] == "X"
