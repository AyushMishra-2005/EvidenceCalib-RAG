from src.verification.nli_verifier import (
    NLIVerifier
)

verifier = NLIVerifier()

claim = (
    "Preterm infants at term show differences "
    "in cerebral white matter development "
    "compared with full-term infants."
)

evidence = [

    (
        "Preterm infants at term showed higher mean "
        "diffusion coefficients in the central white "
        "matter."
    ),

    (
        "Nonmyelinated fibers in the corpus callosum "
        "were visible by diffusion tensor MRI as early "
        "as 28 wk; full-term and preterm infants at "
        "term showed marked differences in white "
        "matter fiber organization."
    ),

    (
        "Preterm infants at term showed lower relative "
        "anisotropy in both areas compared with "
        "full-term infants."
    )
]

print(
    "\n=========================================="
)

print(
    "CLAIM"
)

print(
    "=========================================="
)

print(
    claim
)

print(
    "\n=========================================="
)

print(
    "VERIFYING EVIDENCE"
)

print(
    "==========================================\n"
)


probabilities = verifier.verify(
    claim,
    evidence
)

for i, probs in enumerate(
    probabilities,
    start=1
):

    contradiction = (
        probs[0].item()
    )

    entailment = (
        probs[1].item()
    )

    neutral = (
        probs[2].item()
    )

    predicted_index = (
        probs.argmax().item()
    )


    predicted_label = (
        verifier.labels[
            predicted_index
        ]
    )

    print(
        f"Evidence {i}"
    )

    print(
        f"Text: {evidence[i - 1]}"
    )

    print(
        f"Prediction: "
        f"{predicted_label}"
    )

    print(
        f"Contradiction: "
        f"{contradiction:.4f}"
    )

    print(
        f"Entailment:    "
        f"{entailment:.4f}"
    )

    print(
        f"Neutral:       "
        f"{neutral:.4f}"
    )

    print(
        "-" * 60
    )