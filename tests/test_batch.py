from app.batch import compare_batch

ORIGINAL = '''
def find_max(numbers):
    best = numbers[0]
    for n in numbers:
        if n > best:
            best = n
    return best
'''
RENAMED = '''
def biggest(xs):
    top = xs[0]
    for item in xs:
        if item > top:
            top = item
    return top
'''
UNRELATED = '''
class Stack:
    def __init__(self):
        self.items = []
    def push(self, x):
        self.items.append(x)
    def pop(self):
        return self.items.pop()
'''
BROKEN = "def oops(:\n    pass"
TINY = "x = 1"

def test_flags_only_the_copied_pair():
    r = compare_batch({"alice.py": ORIGINAL, "bob.py": RENAMED, "cara.py": UNRELATED})
    assert len(r["flagged"]) == 1
    pair = r["flagged"][0]
    assert {pair["a"], pair["b"]} == {"alice.py", "bob.py"}
    assert pair["similarity"] > 0.99

def test_bad_files_do_not_break_batch():
    r = compare_batch({"a.py": ORIGINAL, "b.py": RENAMED, "broken.py": BROKEN, "tiny.py": TINY})
    assert "broken.py" in r["errors"]
    assert r["skipped"] == ["tiny.py"]
    assert r["compared"] == 2
    assert len(r["flagged"]) == 1

def test_fewer_than_two_valid_files():
    r = compare_batch({"a.py": ORIGINAL, "broken.py": BROKEN})
    assert r["flagged"] == [] and r["compared"] == 1