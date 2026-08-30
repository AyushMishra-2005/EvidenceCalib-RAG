from sentence_transformers import CrossEncoder


class EvidenceVerifier:

    def __init__(self):

        self.model = CrossEncoder(
            "cross-encoder/nli-deberta-v3-base",
            device="cuda"
        )

    def verify(
        self,
        claim,
        evidence
    ):

        results = []

        for item in evidence:

            evidence_text = item[
                "metadata"
            ]["text"]

            scores = self.model.predict(
                [
                    (
                        evidence_text,
                        claim
                    )
                ]
            )

            score = scores[0]

            results.append({
                "evidence": evidence_text,
                "scores": score.tolist()
            })

        return results