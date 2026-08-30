import torch

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)


class NLIVerifier:

    def __init__(self):

        self.model_name = (
            "cross-encoder/nli-deberta-v3-base"
        )

        if not torch.cuda.is_available():

            raise RuntimeError(
                "CUDA is not available. "
                "Please check your PyTorch CUDA installation."
            )

        self.device = torch.device("cuda")

        print(
            f"Using device: {self.device}"
        )

        print(
            f"Loading NLI model: "
            f"{self.model_name}"
        )

        self.tokenizer = (
            AutoTokenizer.from_pretrained(
                self.model_name
            )
        )

        self.model = (
            AutoModelForSequenceClassification
            .from_pretrained(
                self.model_name
            )
            .to(self.device)
        )

        # Evaluation mode
        self.model.eval()

        print(
            "NLI model loaded on CUDA"
        )

        self.labels = {
            int(index): label.upper()
            for index, label
            in self.model.config.id2label.items()
        }

        print(
            "NLI labels:"
        )

        print(
            self.labels
        )


    def verify(
        self,
        claim,
        evidence
    ):

        """
        Compare a claim against multiple
        evidence sentences.

        Returns:
            probabilities

        Shape:

            [number_of_evidence, 3]

        Label order is determined by
        the model itself.
        """

        if not evidence:

            return []

        claims = [
            claim
            for _ in evidence
        ]

        inputs = self.tokenizer(

            evidence,

            claims,

            padding=True,

            truncation=True,

            return_tensors="pt"
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.no_grad():

            outputs = self.model(
                **inputs
            )

        probabilities = torch.softmax(
            outputs.logits,
            dim=-1
        )


        return probabilities