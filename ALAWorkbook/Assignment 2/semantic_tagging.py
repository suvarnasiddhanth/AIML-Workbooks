"""
AME 5151 - Applied Linear Algebra Lab, Assignment 2
Semantic Tagging with GloVe and NumPy

Run:  python semantic_tagging.py
Requires: numpy, gensim  (pip install numpy gensim)
"""

import math
import string
import sys
from dataclasses import dataclass
import random
import numpy as np
from typing_extensions import Self 

# ----------------------------------------------------------------------
# Vector class
# ----------------------------------------------------------------------

"""@dataclass(frozen=True)"""
class Vector:
    elements: tuple[int | float, ...] = ()
    def __init__(self, src=None) -> Self:
        if src is None:
            self.elements = ()
        else:
            elements = tuple(src)
            for x in elements:
                if not isinstance(x, (int, float)):
                    raise TypeError(f"Scalar must be a number: {type(x)}")
            self.elements = elements
        object.__setattr__(self, "elements", elements)

    def __add__(self, t: Self) -> Self:
        if not isinstance(t, Vector):
            raise TypeError(f"Expected Vec: {type(t)}")
        if len(self.elements) != len(t):
            raise TypeError(f"Type error - vectors must be of same dimensions")
        return Vector([round(x + y, 5) for x, y in zip(self.elements, t.elements)])


    def __rmul__(self, scalar: int | float) -> Self:
        if not isinstance(scalar, (int, float)):
            raise TypeError(f"Vector multiplication with invalid type: {type(scalar)}")
        return Vector([round(x * scalar, 5) for x in self.elements])

    def __imul__(self, scalar: int | float) -> Self:
        #Tuples cannot be inplace multiplied so function just returns another value, assignment will simply overwrite
        if not isinstance(scalar, (int, float)):
            raise TypeError(f"Vector multiplication with invalid type: {type(scalar)}")
        return Vector(round(x * scalar, 5) for x in self.elements)

    def mean(self) -> int | float:
        #Return the arithmetic mean of the vector entries.
        if not self.elements:
            raise ValueError("Vector is blank")
        return sum(self.elements) / len(self.elements)

    def demean(self) -> Self:
        #Return a new vector whose entries have the original vector's mean subtracted from them.
        mean = self.mean()
        return Vector(round(x - mean, 5) for x in self.elements) if mean else None

    def std(self) -> float:
        #Return the standard deviation.
        demeaned = self.demean()
        squared_deviations = [ deviation ** 2 for deviation in demeaned.elements ]
        return math.sqrt(sum(squared_deviations) / len(squared_deviations))

    def __repr__(self) -> str:
        return repr(self.elements)

    def __len__(self) -> int:
        return len(self.elements)

    def __sub__(self, t: Self) -> Self:
        if not isinstance(t, Vector):
            raise TypeError(f"Expected Vec: {type(t)}")
        if len(self.elements) != len(t.elements):
            raise TypeError("Type error - vectors must be of same dimensions")
        return Vector(round(x - y, 5)for x, y in zip(self.elements, t.elements))

    def __neg__(self) -> Self:
        return Vector(round(-x, 5) for x in self.elements)

    def __radd__(self, other):
        if isinstance(other, (int, float)) and other == 0:
            return self
        if not isinstance(other, Vector):
            raise TypeError(f"Expected Vec: {type(other)}")
        return other + self

    def __iadd__(self, other):
        # Vec is immutable, so return a new vector.
        return self + other


    # return a vector of @n zeroes. precondition: @n > 0
    @staticmethod
    def zeros(vecsize: int) -> Self:
        if not isinstance(vecsize, int):
            raise TypeError("Value must be an integer")
        if vecsize <= 0:
            raise ValueError("Value must be greater than 0")
        return Vector(0 for _ in range(vecsize))

    # return a vector of @n. precondition: @n > 0
    @staticmethod
    def ones(vecsize: int) -> Self:
        if not isinstance(vecsize, int):
            raise TypeError("Value must be an integer")
        if vecsize <= 0:
            raise ValueError("Value must be greater than 0")

        return Vector(1 for _ in range(vecsize))

    # return a vector of @n uniformly distributed numbers in [0, 1]. precondition: @n > 0
    @staticmethod
    def uniform(vecsize: int) -> Self:
        if not isinstance(vecsize, int):
            raise TypeError("n must be an integer")
        if vecsize <= 0:
            raise ValueError("n must be greater than 0")
        return Vector(random.uniform(0, 1) for _ in range(vecsize))

    def dot(self, other):
        return sum(a * b for a, b in zip(self.elements, other.elements))

    # Calculates the Euclidean norm (L2 norm) of the vector.
    # sqrt(e[0]^2 + e[1]^2 + e[2]^2 + ... + e[n-1]^2)
    def norm(self) -> float:
        return math.sqrt(sum(x ** 2 for x in self.elements))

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
TEXT_FILE = "input_text.txt"   # <-- change to your file name


# ----------------------------------------------------------------------
# Part C: preprocessing
# ----------------------------------------------------------------------
def preprocess(text, stopwords=STOPWORDS):
    """
    Returns (n_raw_tokens, tokens) where tokens are the tokens left after
    lowercasing, punctuation removal, splitting, stopword removal and the
    length filter (len <= 2 removed), in original order, repeats kept.
    """
    print("Preprocessing started")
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
    print("Text matric building started.")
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
