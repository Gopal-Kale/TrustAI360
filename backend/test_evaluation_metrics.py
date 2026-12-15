import pytest

from engine.evaluation_metrics import EvaluationMetrics


def test_perfect_predictions():

    actual = [1, 0, 1, 0]
    predicted = [1, 0, 1, 0]

    result = EvaluationMetrics.calculate_metrics(
        actual, predicted
    )

    assert result["accuracy"] == 1.0
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0


def test_incorrect_predictions():

    actual = [1, 0, 1, 0]
    predicted = [0, 1, 0, 1]

    result = EvaluationMetrics.calculate_metrics(
        actual, predicted
    )

    assert result["accuracy"] == 0.0
    assert result["precision"] == 0.0
    assert result["recall"] == 0.0
    assert result["f1_score"] == 0.0


def test_empty_dataset():

    with pytest.raises(ValueError):
        EvaluationMetrics.calculate_metrics([], [])


def test_different_dataset_lengths():

    with pytest.raises(ValueError):
        EvaluationMetrics.calculate_metrics(
            [1, 0], [1]
        )


def test_confusion_counts():

    actual = [1, 1, 0, 0]
    predicted = [1, 0, 1, 0]

    result = EvaluationMetrics.calculate_metrics(
        actual, predicted
    )

    assert result["true_positive"] == 1
    assert result["true_negative"] == 1
    assert result["false_positive"] == 1
    assert result["false_negative"] == 1