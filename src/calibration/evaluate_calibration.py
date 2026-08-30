import json
import math

import numpy as np

from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    log_loss
)

from src.calibration.pipeline import (
    CalibrationPipeline
)

from src.calibration.calibrator import (
    ConfidenceCalibrator
)


FILE = (
    "data/benchmarks/scifact/"
    "claims_dev.jsonl"
)


def load_claims():

    claims = []

    with open(
        FILE,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            item = json.loads(
                line
            )

            if "evidence" not in item:
                continue

            evidence = item.get(
                "evidence",
                {}
            )

            labels = []

            for doc_id, entries in evidence.items():

                for entry in entries:

                    label = entry.get(
                        "label"
                    )

                    if label in (
                        "SUPPORT",
                        "CONTRADICT"
                    ):

                        labels.append(
                            label
                        )

            if not labels:
                continue

            support_count = labels.count(
                "SUPPORT"
            )

            contradict_count = labels.count(
                "CONTRADICT"
            )

            if support_count >= contradict_count:

                gold = "SUPPORT"

            else:

                gold = "CONTRADICT"

            claims.append({
                "id": item["id"],
                "claim": item["claim"],
                "gold": gold
            })

    return claims


def expected_calibration_error(
    confidences,
    correctness,
    bins=10
):

    confidences = np.asarray(
        confidences
    )

    correctness = np.asarray(
        correctness
    )

    total = len(
        confidences
    )

    ece = 0.0

    for i in range(bins):

        lower = i / bins
        upper = (i + 1) / bins

        if i == bins - 1:

            mask = (
                (confidences >= lower)
                &
                (confidences <= upper)
            )

        else:

            mask = (
                (confidences >= lower)
                &
                (confidences < upper)
            )

        if not np.any(mask):
            continue

        bin_confidence = np.mean(
            confidences[mask]
        )

        bin_accuracy = np.mean(
            correctness[mask]
        )

        fraction = (
            np.sum(mask)
            /
            total
        )

        ece += (
            fraction
            *
            abs(
                bin_accuracy
                -
                bin_confidence
            )
        )

    return float(ece)


def find_threshold(
    confidences,
    correctness
):

    best_threshold = 0.0
    best_score = -1.0

    for threshold in np.arange(
        0.00,
        1.01,
        0.01
    ):

        selected = (
            confidences >= threshold
        )

        if np.sum(selected) < 10:
            continue

        coverage = np.mean(
            selected
        )

        accuracy = np.mean(
            correctness[selected]
        )

        score = (
            accuracy
            *
            math.sqrt(coverage)
        )

        if score > best_score:

            best_score = score
            best_threshold = threshold

    return best_threshold


claims = load_claims()

print(
    f"Evaluating {len(claims)} labeled "
    f"development claims..."
)

pipeline = CalibrationPipeline()

raw_confidences = []
correctness = []

predictions = []

for i, item in enumerate(
    claims,
    start=1
):

    result = pipeline.run(
        item["claim"]
    )

    prediction = result[
        "prediction"
    ]

    correct = (
        prediction
        ==
        item["gold"]
    )

    raw_confidences.append(
        result["confidence"]
    )

    correctness.append(
        1 if correct else 0
    )

    predictions.append(
        prediction
    )

    if i % 25 == 0:

        print(
            f"Processed {i}/"
            f"{len(claims)}"
        )


raw_confidences = np.asarray(
    raw_confidences
)

correctness = np.asarray(
    correctness
)


accuracy = np.mean(
    correctness
)

raw_brier = brier_score_loss(
    correctness,
    raw_confidences
)

raw_ece = expected_calibration_error(
    raw_confidences,
    correctness
)

raw_log_loss = log_loss(
    correctness,
    np.clip(
        raw_confidences,
        0.001,
        0.999
    )
)


print("\n================================")
print("BEFORE CALIBRATION")
print("================================")

print(
    f"Accuracy: "
    f"{accuracy:.4f}"
)

print(
    f"Brier Score: "
    f"{raw_brier:.4f}"
)

print(
    f"ECE: "
    f"{raw_ece:.4f}"
)

print(
    f"Log Loss: "
    f"{raw_log_loss:.4f}"
)


calibrator = ConfidenceCalibrator()

calibrator.fit(
    raw_confidences,
    correctness
)

calibrated_confidences = (
    calibrator.calibrate_many(
        raw_confidences
    )
)

calibrated_confidences = np.asarray(
    calibrated_confidences
)


calibrated_brier = brier_score_loss(
    correctness,
    calibrated_confidences
)

calibrated_ece = (
    expected_calibration_error(
        calibrated_confidences,
        correctness
    )
)

calibrated_log_loss = log_loss(
    correctness,
    np.clip(
        calibrated_confidences,
        0.001,
        0.999
    )
)


threshold = find_threshold(
    calibrated_confidences,
    correctness
)


selected = (
    calibrated_confidences
    >= threshold
)

coverage = np.mean(
    selected
)

if np.sum(selected) > 0:

    selective_accuracy = np.mean(
        correctness[selected]
    )

else:

    selective_accuracy = 0.0


abstention_rate = (
    1.0 - coverage
)


print("\n================================")
print("AFTER CALIBRATION")
print("================================")

print(
    f"Brier Score: "
    f"{calibrated_brier:.4f}"
)

print(
    f"ECE: "
    f"{calibrated_ece:.4f}"
)

print(
    f"Log Loss: "
    f"{calibrated_log_loss:.4f}"
)


print("\n================================")
print("ABSTENTION THRESHOLD")
print("================================")

print(
    f"Threshold: "
    f"{threshold:.2f}"
)

print(
    f"Coverage: "
    f"{coverage:.4f}"
)

print(
    f"Selective Accuracy: "
    f"{selective_accuracy:.4f}"
)

print(
    f"Abstention Rate: "
    f"{abstention_rate:.4f}"
)


with open(
    "models/calibrator/threshold.txt",
    "w"
) as f:

    f.write(
        str(threshold)
    )


np.save(
    "models/calibrator/dev_confidences.npy",
    calibrated_confidences
)

np.save(
    "models/calibrator/dev_correctness.npy",
    correctness
)

print(
    "\nCalibration model saved."
)

print(
    "Threshold saved."
)