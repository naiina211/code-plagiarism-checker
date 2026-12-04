from app.batch import compare_batch
from app.functions import compare_functions, extract_functions

# Alice's file: original program that happens to contain the helper we care about
ALICE = '''
def find_max(numbers):
    best = numbers[0]
    for n in numbers:
        if n > best:
            best = n
    return best

def average(values):
    total = 0
    for v in values:
        total += v
    return total / len(values)
'''

# Bob copied ONLY find_max (renamed), the rest of his file is different
BOB = '''
class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, name, qty):
        if name in self.items:
            self.items[name] += qty
        else:
            self.items[name] = qty

    def remove(self, name, qty):
        if name not in self.items or self.items[name] < qty:
            raise ValueError("not enough stock")
        self.items[name] -= qty

def biggest(xs):
    top = xs[0]
    for item in xs:
        if item > top:
            top = item
    return top
'''

CARA = '''
def fib(n):
    a, b = 0, 1
    while n > 0:
        a, b = b, a + b
        n -= 1
    return a

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, n):
        if n % i == 0:
            return False
    return True
'''

SUBS = {"alice.py": ALICE, "bob.py": BOB, "cara.py": CARA}


def test_extract_functions_skips_trivial():
    names = [f[0] for f in extract_functions(BOB)]
    assert "biggest" in names and "add" in names
    assert "__init__" not in names          # one-liner, too small


def test_copied_function_found():
    res = compare_functions(SUBS)
    assert len(res) == 1
    r = res[0]
    assert {r["a"], r["b"]} == {"alice.py", "bob.py"}
    assert r["matches"][0]["similarity"] > 0.99
    assert {r["matches"][0]["a_function"], r["matches"][0]["b_function"]} == {"find_max", "biggest"}


def test_whole_file_score_misses_it():
    # this is WHY function-level matching exists
    whole = compare_batch(SUBS, threshold=0.8)
    assert whole["flagged"] == []