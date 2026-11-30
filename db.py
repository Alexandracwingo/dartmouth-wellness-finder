"""Shared helpers: connect to IRIS and turn text into embedding vectors."""
import os

import iris
from sentence_transformers import SentenceTransformer

# Small, free model that runs on a laptop. Produces 384-number vectors.
MODEL_NAME = "all-MiniLM-L6-v2"
VECTOR_DIM = 384
TABLE = "Wellness.Resource"

_model = None


def get_model():
    """Load the embedding model once and reuse it."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed(text):
    """Convert text to the comma-separated string format IRIS's TO_VECTOR() expects."""
    vector = get_model().encode(text, normalize_embeddings=True)
    return ",".join(f"{x:.6f}" for x in vector)


def connect():
    """Open a DB-API connection to the IRIS container started by docker-compose."""
    return iris.connect(
        hostname=os.getenv("IRIS_HOST", "localhost"),
        port=int(os.getenv("IRIS_PORT", "1972")),
        namespace=os.getenv("IRIS_NAMESPACE", "USER"),
        username=os.getenv("IRIS_USERNAME", "demo"),
        password=os.getenv("IRIS_PASSWORD", "demo"),
    )
