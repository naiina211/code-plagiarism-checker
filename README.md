# Code Plagiarism Checker

Flags structurally similar Python submissions. It compares the *shape* of the code
(via the AST), so renaming variables, changing constants, or editing comments and
formatting does not hide copying.

Built with Python, FastAPI, the `ast` module and scikit-learn.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                           # all tests should pass
```

## Run

```bash
uvicorn app.main:app --reload
```

- Upload page: http://127.0.0.1:8000/
- API docs:    http://127.0.0.1:8000/docs

## API

`POST /compare` (multipart form)

| Field | Type | Description |
|---|---|---|
| `files` | 2+ files | Python submissions (max 200 files, 1 MB each) |
| `template` | file, optional | Starter code given to students; its structure is ignored |
| `threshold` | query, 0-1, default 0.8 | Flag whole-file pairs at or above this score |
| `function_threshold` | query, 0-1, default 0.9 | Flag similar functions at or above this score |

```bash
curl -X POST "http://127.0.0.1:8000/compare?threshold=0.8" \
  -F "files=@alice.py" -F "files=@bob.py" -F "files=@cara.py" \
  -F "template=@starter.py"
```

Response:

```json
{
  "flagged":  [{"a": "alice.py", "b": "bob.py", "similarity": 0.97}],
  "function_matches": [{
    "a": "alice.py", "b": "bob.py", "max_similarity": 1.0,
    "matches": [{"a_function": "find_max", "a_line": 2,
                 "b_function": "biggest", "b_line": 17, "similarity": 1.0}]
  }],
  "errors":  {"broken.py": "SyntaxError: invalid syntax (line 1)"},
  "skipped": ["tiny.py"],
  "compared": 3
}
```

## How it works

1. **Normalize** (`app/normalizer.py`): parse each file to an AST and emit only node
   types. Variable, function and argument names collapse to placeholders, constants
   keep only their type, docstrings and imports are dropped.
2. **Vectorize** (`app/similarity.py`): build n-grams (length 3 to 5) over the tokens and weight
   them with TF-IDF, so rare shared patterns count more than boilerplate.
3. **Compare**: cosine similarity between every pair (`app/batch.py`).
4. **Function level** (`app/functions.py`): every function is scored separately across
   all files, which catches one copied function inside an otherwise original file.
5. **Template** : n-grams from the starter code are removed before scoring.

## Tuning

- Thresholds depend on the assignment. Simple tasks produce high scores for honest
  students, so check a few known-honest submissions and adjust.
- Scores are most meaningful with 10+ submissions, because TF-IDF learns which
  patterns are common from the batch itself.
- A high score is a reason to look, not proof. Always review flagged code by hand.

## Known limitations

- Python only (`ast`). Other languages would need `tree-sitter`.
- `for` and `while` versions of the same logic score as different.
- Reordering independent statements lowers the score.
- Functions under 15 AST tokens and files under 10 are skipped as too generic.

## Project layout

```
app/
  normalizer.py   AST -> structure tokens
  similarity.py   n-gram TF-IDF + cosine similarity, template exclusion
  batch.py        whole-file comparison, error handling
  functions.py    function-level matching
  main.py         FastAPI app
  static/index.html   upload page
tests/            pytest suite
```