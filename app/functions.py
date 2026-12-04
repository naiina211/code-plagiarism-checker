"""Step 5: function-level matching.

Whole-file scores miss the case where a student copies ONE function into an
otherwise original file. Here we normalize every function separately, put all
functions from all files in one TF-IDF space, and report cross-file matches.
"""
import ast
from typing import Dict, FrozenSet, List, Optional, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.normalizer import normalize_node
from app.similarity import _build_vectorizer

MIN_FUNC_TOKENS = 15  # ignore tiny functions (getters, one-liners): too generic


def extract_functions(source: str) -> List[Tuple[str, int, List[str]]]:
    """Return [(function_name, line_number, tokens)] for every function/method."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError):
        return []
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            tokens = normalize_node(node)
            if len(tokens) >= MIN_FUNC_TOKENS:
                found.append((node.name, node.lineno, tokens))
    return found


def compare_functions(
    submissions: Dict[str, str],
    threshold: float = 0.9,
    ngram_range=(3, 5),
    exclude: Optional[FrozenSet[str]] = None,
) -> List[dict]:
    """Find similar functions across DIFFERENT files.

    Returns one entry per file pair, sorted most suspicious first:
      {"a": "alice.py", "b": "bob.py", "max_similarity": 1.0,
       "matches": [{"a_function": "find_max", "a_line": 2,
                    "b_function": "biggest",  "b_line": 10, "similarity": 1.0}]}
    """
    names = list(submissions)
    owners: List[int] = []   # index into `names` for each function
    meta: List[Tuple[str, int]] = []
    docs: List[str] = []

    for idx, name in enumerate(names):
        for fname, line, tokens in extract_functions(submissions[name]):
            owners.append(idx)
            meta.append((fname, line))
            docs.append(" ".join(tokens))

    if len(set(owners)) < 2:
        return []

    try:
        tfidf = _build_vectorizer(ngram_range, exclude).fit_transform(docs)
    except ValueError:      # empty vocabulary
        return []

    sim = cosine_similarity(tfidf)
    owners_arr = np.array(owners)
    upper = np.triu(np.ones(sim.shape, dtype=bool), k=1)
    cross_file = owners_arr[:, None] != owners_arr[None, :]
    ii, jj = np.where(upper & cross_file & (sim >= threshold))

    grouped: Dict[Tuple[int, int], List[dict]] = {}
    for i, j in zip(ii, jj):
        fa, fb = (i, j) if owners[i] < owners[j] else (j, i)   # keep file order stable
        key = (owners[fa], owners[fb])
        grouped.setdefault(key, []).append({
            "a_function": meta[fa][0], "a_line": meta[fa][1],
            "b_function": meta[fb][0], "b_line": meta[fb][1],
            "similarity": round(float(sim[i, j]), 4),
        })

    results = []
    for (a, b), matches in grouped.items():
        matches.sort(key=lambda m: m["similarity"], reverse=True)
        results.append({
            "a": names[a], "b": names[b],
            "max_similarity": matches[0]["similarity"],
            "matches": matches,
        })
    results.sort(key=lambda r: (r["max_similarity"], len(r["matches"])), reverse=True)
    return results