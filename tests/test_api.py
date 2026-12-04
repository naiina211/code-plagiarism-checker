from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

A = "def f(xs):\n    m = xs[0]\n    for x in xs:\n        if x > m:\n            m = x\n    return m\n"
B = "def g(nums):\n    top = nums[0]\n    for n in nums:\n        if n > top:\n            top = n\n    return top\n"
C = "class S:\n    def __init__(self):\n        self.items = []\n    def push(self, x):\n        self.items.append(x)\n"


def _files(**named):
    return [("files", (name, src, "text/x-python")) for name, src in named.items()]


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_flags_copied_pair():
    r = client.post("/compare", files=_files(alice=A, bob=B, cara=C))
    assert r.status_code == 200
    flagged = r.json()["flagged"]
    assert len(flagged) == 1
    assert {flagged[0]["a"], flagged[0]["b"]} == {"alice", "bob"}


def test_needs_two_files():
    r = client.post("/compare", files=_files(only=A))
    assert r.status_code == 400


def test_non_utf8_reported_not_crashed():
    files = _files(a=A, b=B) + [("files", ("bin.py", b"\xff\xfe\x00bad", "text/plain"))]
    r = client.post("/compare", files=files)
    assert r.status_code == 200
    assert "bin.py" in r.json()["errors"]


def test_duplicate_filenames_both_kept():
    files = [("files", ("main.py", A, "text/plain")), ("files", ("main.py", B, "text/plain"))]
    r = client.post("/compare", files=files)
    pair = r.json()["flagged"][0]
    assert {pair["a"], pair["b"]} == {"main.py", "main_2.py"}


def test_function_matches_in_response():
    from tests.test_functions import ALICE, BOB, CARA
    r = client.post("/compare", files=_files(alice=ALICE, bob=BOB, cara=CARA))
    body = r.json()
    assert body["flagged"] == []                 # whole-file check misses it
    assert len(body["function_matches"]) == 1    # function-level check catches it


def test_template_upload_removes_starter_code_matches():
    from tests.test_template import ALICE_OWN, BOB_OWN, CARA_OWN, SUBS, TEMPLATE
    files = [("files", (n, src, "text/plain")) for n, src in SUBS.items()]
    without = client.post("/compare", files=files).json()
    assert len(without["function_matches"]) > 0
    with_t = client.post("/compare", files=files + [("template", ("starter.py", TEMPLATE, "text/plain"))]).json()
    assert with_t["function_matches"] == []


def test_upload_page_served():
    r = client.get("/")
    assert r.status_code == 200 and "Plagiarism Checker" in r.text