"""
AME 5151 - Applied Linear Algebra Lab, Assignment 2
Semantic Tagging with GloVe and NumPy

Run:  python semantic_tagging.py
Requires: numpy, gensim  (pip install numpy gensim)
"""

import math
import string
import sys

import numpy as np


# ----------------------------------------------------------------------
# Vector class
# ----------------------------------------------------------------------
# NOTE: This is a stand-in so the file runs on its own. Replace this class
# with your own tuple-based Vector class from the earlier lab (e.g.
# `from vector import Vector`). It must support Vector(iterable) and
# .cosine_similarity(other).
class Vector:
    def __init__(self, components):
        self.components = tuple(float(c) for c in components)

    def __len__(self):
        return len(self.components)

    def add(self, other):
        return Vector(a + b for a, b in zip(self.components, other.components))

    def scale(self, c):
        return Vector(c * a for a in self.components)

    def dot(self, other):
        return sum(a * b for a, b in zip(self.components, other.components))

    def norm(self):
        return math.sqrt(self.dot(self))

    def cosine_similarity(self, other):
        n1, n2 = self.norm(), other.norm()
        if n1 == 0.0 or n2 == 0.0:
            raise ValueError("Cosine similarity undefined for a zero vector.")
        return self.dot(other) / (n1 * n2)


# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------
# Part A: 20 tags (single- or multi-word). Multi-word tags are written with
# spaces, e.g. "higher education"; document any you use in your report.
TAGS = [
    "research", "innovation", "education", "university", "students",
    "faculty", "campus", "engineering", "medicine", "technology",
    "curriculum", "collaboration", "publication", "laboratory",
    "scholarship", "mentorship", "internship", "entrepreneurship",
    "accreditation", "alumni",
]

# Part C: starter stopword set, expanded with common function words.
# Document in your report what you added beyond the starter set.
STOPWORDS = {
    # starter set from the assignment
    "the", "a", "an", "and", "or", "of", "to",
    "in", "on", "for", "is", "are", "was", "were",
    "with", "at", "by", "from",
    # additions (pronouns, demonstratives, auxiliaries, etc.)
    "it", "its", "this", "that", "these", "those", "our", "we", "us",
    "you", "your", "they", "them", "their", "he", "she", "his", "her",
    "i", "my", "me", "be", "been", "being", "has", "have", "had",
    "will", "would", "can", "could", "as", "but", "not", "so", "if",
    "than", "then", "also", "all", "more", "who", "which", "what",
    "when", "where", "how", "do", "does", "did", "about", "into",
    "over", "out", "up", "just", "one",
}

GLOVE_NAME = "glove-wiki-gigaword-50"
DIM = 50

# ----------------------------------------------------------------------
# >>> LOAD YOUR INPUT TEXT HERE <<<
# Path to the plain-text file (<= 400 words of Manipal University text
# collected from LinkedIn posts; cite sources separately).
# ----------------------------------------------------------------------
TEXT_FILE = "manipal_linkedin.txt"   # <-- change to your file name


# ----------------------------------------------------------------------
# Part C: preprocessing
# ----------------------------------------------------------------------
def preprocess(text, stopwords=STOPWORDS):
    """
    Returns (n_raw_tokens, tokens) where tokens are the tokens left after
    lowercasing, punctuation removal, splitting, stopword removal and the
    length filter (len <= 2 removed), in original order, repeats kept.
    """
    n_raw = len(text.split())
    text = text.lower()
    # remove punctuation (this also strips '#' from hashtags and '@')
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = text.split()
    tokens = [t for t in tokens if t not in stopwords]
    tokens = [t for t in tokens if len(t) > 2]
    return n_raw, tokens


# ----------------------------------------------------------------------
# Part D: matrices
# ----------------------------------------------------------------------
def build_tag_matrix(model, tags):
    """
    Returns (tag_names, T) with T of shape (len(tags), 50).
    Multi-word tags use the mean of component word vectors.
    Raises ValueError if any component word is not in the vocabulary.
    """
    rows = []
    tag_names = []
    for tag in tags:
        words = tag.lower().split()
        if not words:
            raise ValueError("Empty tag.")
        for w in words:
            if w not in model.key_to_index:
                raise ValueError(f"Tag not in vocabulary: {w!r} (in tag {tag!r})")
        vecs = np.array([model[w] for w in words], dtype=float)
        rows.append(vecs.mean(axis=0))
        tag_names.append(tag)
    return tag_names, np.vstack(rows)


def build_text_matrix(model, tokens):
    """
    Returns (in_vocab_tokens, oov_tokens, W). Order and repetitions of
    in-vocabulary tokens are preserved; W has shape (n, 50).
    """
    in_vocab_tokens = []
    oov_tokens = []
    for t in tokens:
        if t in model.key_to_index:
            in_vocab_tokens.append(t)
        else:
            oov_tokens.append(t)
    if in_vocab_tokens:
        W = np.vstack([np.asarray(model[t], dtype=float) for t in in_vocab_tokens])
    else:
        W = np.empty((0, DIM))
    return in_vocab_tokens, oov_tokens, W


# ----------------------------------------------------------------------
# Part E: similarity matrix with the Vector class (loops)
# ----------------------------------------------------------------------
def similarity_matrix_vector_class(W, T):
    """S[i][j] = Vector(W[i]).cosine_similarity(Vector(T[j])); nested loops."""
    n_words, n_tags = W.shape[0], T.shape[0]
    S = [[0.0] * n_tags for _ in range(n_words)]
    for i in range(n_words):
        for j in range(n_tags):
            S[i][j] = Vector(W[i]).cosine_similarity(Vector(T[j]))
    return S


# ----------------------------------------------------------------------
# Part F: similarity matrix with NumPy
# ----------------------------------------------------------------------
def similarity_matrix_numpy(W, T):
    """S = W_hat @ T_hat.T after row-normalising W and T."""
    W_norm = np.linalg.norm(W, axis=1, keepdims=True)
    T_norm = np.linalg.norm(T, axis=1, keepdims=True)
    if np.any(W_norm == 0) or np.any(T_norm == 0):
        raise ValueError("Zero-norm row found; cosine similarity is undefined.")
    W_hat = W / W_norm
    T_hat = T / T_norm
    return W_hat @ T_hat.T


# ----------------------------------------------------------------------
# Part H: max-pool ranking
# ----------------------------------------------------------------------
def rank_tags(tag_names, S, in_vocab_tokens):
    """
    score[j] = max_i S[i, j]. Returns a list of (tag, score, best_word)
    sorted by descending score.
    """
    S = np.asarray(S)
    best_idx = np.argmax(S, axis=0)               # row index of max per column
    scores = S[best_idx, np.arange(S.shape[1])]   # max per column
    results = [
        (tag_names[j], float(scores[j]), in_vocab_tokens[best_idx[j]])
        for j in range(len(tag_names))
    ]
    results.sort(key=lambda r: r[1], reverse=True)
    return results


# ----------------------------------------------------------------------
# Main program
# ----------------------------------------------------------------------
def main():
    # ---- Load embedding model ----
    import gensim.downloader as api
    print(f"Loading {GLOVE_NAME} ...")
    model = api.load(GLOVE_NAME)

    # ---- Load input text (Part B) ----
    # >>> The text file is read here. Put your LinkedIn text in TEXT_FILE. <<<
    with open(TEXT_FILE, "r", encoding="utf-8") as f:
        text = f.read()

    # ---- Preprocess (Part C) ----
    n_raw, tokens = preprocess(text)
    in_vocab_tokens, oov_tokens, W = build_text_matrix(model, tokens)

    print("\n=== Token statistics ===")
    print(f"Tokens before preprocessing : {n_raw}")
    print(f"Tokens after preprocessing  : {len(tokens)}")
    print(f"In-vocabulary tokens        : {len(in_vocab_tokens)}")
    print(f"Out-of-vocabulary tokens    : {len(oov_tokens)}")
    print(f"Distinct OOV tokens         : {sorted(set(oov_tokens))}")

    # ---- Matrices (Part D) ----
    tag_names, T = build_tag_matrix(model, TAGS)
    print("\n=== Checkpoint ===")
    print("T.shape =", T.shape)
    print("W.shape =", W.shape)

    if len(in_vocab_tokens) == 0:
        sys.exit("Error: the input text contains no in-vocabulary words after "
                 "preprocessing, so the similarity matrix cannot be computed.")

    # ---- Similarities (Parts E, F) ----
    S_vector = np.array(similarity_matrix_vector_class(W, T))
    S_numpy = similarity_matrix_numpy(W, T)

    # ---- Verification (Part G) ----
    print("\n=== Verification ===")
    print("S shape (Vector class):", S_vector.shape)
    print("S shape (NumPy)       :", S_numpy.shape)
    print("np.allclose(S_vector, S_numpy):", np.allclose(S_vector, S_numpy, atol=1e-8))
    print("Max |S_vector - S_numpy|      :", np.max(np.abs(S_vector - S_numpy)))

    # ---- Ranking (Part H) ----
    ranked = rank_tags(tag_names, S_numpy, in_vocab_tokens)
    print("\n=== Top 8 tags (max pooling) ===")
    print(f"{'Rank':<6}{'Tag':<20}{'Score':<9}{'Best-matching text word':<26}{'Match type'}")
    print("-" * 75)
    for rank, (tag, score, word) in enumerate(ranked[:8], start=1):
        # For multi-word tags an exact match is not possible with a single word
        match = "identical" if word == tag else "different"
        print(f"{rank:<6}{tag:<20}{score:<9.4f}{word:<26}{match}")


if __name__ == "__main__":
    main()
