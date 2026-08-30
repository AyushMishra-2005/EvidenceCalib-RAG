import torch
from sentence_transformers import SentenceTransformer


class Embedder:

    def __init__(self):
        device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Using device: {device}")

        self.model = SentenceTransformer(
            "BAAI/bge-base-en-v1.5",
            device=device
        )

    def encode(
        self,
        texts,
        batch_size=32,
        show_progress_bar=False
    ):
        return self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            normalize_embeddings=True
        )