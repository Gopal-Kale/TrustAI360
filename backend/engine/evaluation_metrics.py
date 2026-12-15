class EvaluationMetrics:

    @staticmethod
    def calculate_metrics(actual, predicted):

        if len(actual) != len(predicted):
            raise ValueError(
                "Actual and predicted values must have equal length."
            )

        if not actual:
            raise ValueError(
                "Evaluation dataset cannot be empty."
            )

        true_positive = 0
        true_negative = 0
        false_positive = 0
        false_negative = 0

        for actual_value, predicted_value in zip(
            actual, predicted
        ):

            if actual_value == 1 and predicted_value == 1:
                true_positive += 1

            elif actual_value == 0 and predicted_value == 0:
                true_negative += 1

            elif actual_value == 0 and predicted_value == 1:
                false_positive += 1

            elif actual_value == 1 and predicted_value == 0:
                false_negative += 1

        total = len(actual)

        accuracy = (
            (true_positive + true_negative) / total
        )

        precision = (
            true_positive / (true_positive + false_positive)
            if (true_positive + false_positive) > 0
            else 0
        )

        recall = (
            true_positive / (true_positive + false_negative)
            if (true_positive + false_negative) > 0
            else 0
        )

        f1_score = (
            2 * precision * recall / (precision + recall)
            if (precision + recall) > 0
            else 0
        )

        return {
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1_score, 4),
            "true_positive": true_positive,
            "true_negative": true_negative,
            "false_positive": false_positive,
            "false_negative": false_negative
        }