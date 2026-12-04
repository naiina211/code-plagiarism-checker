"""Turn token sequences into vectors and compare them.

Each submission = list of AST node-type tokens. We build n-grams over the
tokens ("For Name Name If Compare" = a small piece of logic) and weight them
with TF-IDF. Matching n-grams means matching structure.

Step 6 addition: `exclude` is a set of n-grams (taken from the instructor's
starter/template code) that are dropped before scoring, so shared boilerplate
doesn't count as similarity.
"""
from typing import FrozenSet, List, Optional, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.normalizer import normalize

NgramRange = tuple


def _ngrams(tokens: Sequence[str], ngram_range: NgramRange) -> List[str]:
    lo, hi = ngram_range
    return [
        " ".join(tokens[i : i + n])
        for n in range(lo, hi + 1)
        for i in range(len(tokens) - n + 1)
    ]


def template_ngrams(template_source: str, ngram_range: NgramRange = (3, 5)) -> FrozenSet[str]:
    """All n-grams of the starter code. Raises SyntaxError if it doesn't parse."""
    return frozenset(_ngrams(normalize(template_source), ngram_range))


def _build_vectorizer(
    ngram_range: NgramRange = (3, 5),
    exclude: Optional[FrozenSet[str]] = None,
) -> TfidfVectorizer:
    banned = exclude or frozenset()

    def analyzer(doc: str) -> List[str]:
        return [g for g in _ngrams(doc.split(), ngram_range) if g not in banned]

    return TfidfVectorizer(analyzer=analyzer, sublinear_tf=True)


def similarity_matrix(
    sources: Sequence[str],
    ngram_range: NgramRange = (3, 5),
    exclude: Optional[FrozenSet[str]] = None,
) -> List[List[float]]:
    """Pairwise cosine similarity between all submissions (values 0..1)."""
    docs = [" ".join(normalize(src)) for src in sources]
    tfidf = _build_vectorizer(ngram_range, exclude).fit_transform(docs)
    return cosine_similarity(tfidf).tolist()


def compare_two(a: str, b: str, ngram_range: NgramRange = (3, 5)) -> float:
    return similarity_matrix([a, b], ngram_range)[0][1]