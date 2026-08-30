import os
import joblib
import numpy as np

from sklearn.isotonic import IsotonicRegression


class ConfidenceCalibrator:

    def __init__(self, model_path="models/calibrator/isotonic.pkl"):

        self.model_path = model_path
        self.model = None

    def fit(self, confidences, correctness):

        confidences = np.asarray(
            confidences,
            dtype=float
        )

        correctness = np.asarray(
            correctness,
            dtype=float
        )

        self.model = IsotonicRegression(
            y_min=0.0,
            y_max=1.0,
            out_of_bounds="clip"
        )

        self.model.fit(
            confidences,
            correctness
        )

        directory = os.path.dirname(
            self.model_path
        )

        os.makedirs(
            directory,
            exist_ok=True
        )

        joblib.dump(
            self.model,
            self.model_path
        )

    def load(self):

        if not os.path.exists(
            self.model_path
        ):
            raise FileNotFoundError(
                f"Calibrator not found: "
                f"{self.model_path}"
            )

        self.model = joblib.load(
            self.model_path
        )

    def calibrate(self, confidence):

        if self.model is None:
            self.load()

        value = self.model.predict(
            [float(confidence)]
        )[0]

        return float(value)

    def calibrate_many(self, confidences):

        if self.model is None:
            self.load()

        values = self.model.predict(
            np.asarray(
                confidences,
                dtype=float
            )
        )

        return values.tolist()