"""Embeddings similarity demo for the Practical RAG Guide (Part 1).

Embeds a handful of sentences with a small open-source model, then ranks them
against a question by cosine similarity. Runs locally on CPU; the model
(about 90 MB) is downloaded from the Hugging Face Hub on first use.

    pip install -r examples/requirements.txt
    python examples/01-foundations/embeddings_similarity.py
"""

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DOCUMENTS = [
    "Our office is closed on public holidays.",
    "Staff can work from home up to three days a week.",
    "The cafeteria serves lunch from noon until 2 pm.",
    "Remote work requests need a manager's approval.",
    "Python lists keep items in the order you add them.",
]

QUESTION = "Am I allowed to work remotely?"


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cosine similarity between one vector `a` and each row of matrix `b`.

    Divides the dot product by the product of the vector lengths, so the
    result depends only on direction: 1 means same direction, 0 unrelated.
    """
    a_norm = a / np.linalg.norm(a)
    b_norm = b / np.linalg.norm(b, axis=1, keepdims=True)
    return b_norm @ a_norm


def main() -> None:
    model = SentenceTransformer(MODEL_NAME)
    print(f"Model: {MODEL_NAME}")
    print(f"Each text becomes a vector of {model.get_embedding_dimension()} numbers.\n")

    # encode_document / encode_query apply any query or document prompt the
    # model defines. This model has none, so both behave like encode().
    doc_vectors = model.encode_document(DOCUMENTS)
    question_vector = model.encode_query(QUESTION)

    print("First 8 numbers of the question's vector:")
    print(np.round(question_vector[:8], 3), "\n")

    # Our own cosine similarity, written out with NumPy...
    ours = cosine_similarity(question_vector, doc_vectors)
    # ...and the library's built-in version, which should agree.
    library = model.similarity(question_vector, doc_vectors)[0].numpy()
    assert np.allclose(ours, library, atol=1e-5), "similarity mismatch"

    print(f"Question: {QUESTION}\n")
    print("score  document")
    for idx in np.argsort(-ours):
        print(f"{ours[idx]:.3f}  {DOCUMENTS[idx]}")


if __name__ == "__main__":
    main()
