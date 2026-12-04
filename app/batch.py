"""Step 3: compare a whole batch of submissions and rank suspicious pairs."""
from typing import Dict, FrozenSet, List, Optional

from app.normalizer import normalize
from app.similarity import similarity_matrix

MIN_TOKENS = 10  # files shorter than this are too small to compare meaningfully


def compare_batch(
    submissions: Dict[str, str],
    threshold: float = 0.8,
    ngram_range=(3, 5),
    exclude: Optional[FrozenSet[str]] = None,
) -> dict:
    """Compare every pair of submissions.

    submissions: {filename: source_code}
    threshold:   only pairs with similarity >= threshold are flagged

    Returns:
        {
          "flagged": [{"a": ..., "b": ..., "similarity": 0.97}, ...],  # sorted high -> low
          "errors":  {"bad.py": "SyntaxError: ... (line 3)"},          # could not be parsed
          "skipped": ["empty.py"],                                      # too short to compare
          "compared": 12,                                               # files actually compared
        }
    """
    valid: Dict[str, str] = {}
    errors: Dict[str, str] = {}
    skipped: List[str] = []

    for name, src in submissions.items():
        try:
            tokens = normalize(src)
        except SyntaxError as e:
            errors[name] = f"SyntaxError: {e.msg} (line {e.lineno})"
            continue
        except (ValueError, RecursionError) as e:  # null bytes, absurdly deep nesting
            errors[name] = f"{type(e).__name__}: {e}"
            continue
        if len(tokens) < MIN_TOKENS:
            skipped.append(name)
            continue
        valid[name] = src

    result = {"flagged": [], "errors": errors, "skipped": skipped, "compared": len(valid)}
    if len(valid) < 2:
        return result

    names = list(valid)
    try:
        matrix = similarity_matrix([valid[n] for n in names], ngram_range, exclude)
    except ValueError:  # everything was template code: nothing left to compare
        return result

    for i in range(len(names)):
        for j in range(i + 1, len(names)):      # upper triangle only: each pair once
            score = matrix[i][j]
            if score >= threshold:
                result["flagged"].append(
                    {"a": names[i], "b": names[j], "similarity": round(score, 4)}
                )

    result["flagged"].sort(key=lambda p: p["similarity"], reverse=True)
    return result