from app.batch import compare_batch
from app.functions import compare_functions
from app.similarity import template_ngrams

# Instructor's starter code, every student keeps it
TEMPLATE = '''
def load_data(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            parts = line.strip().split(",")
            if len(parts) == 3:
                rows.append(parts)
    return rows

def report(rows):
    for row in rows:
        if row[0] == "x":
            print(row[1], row[2])
        else:
            print("skip", row[0])
'''

# Each student's OWN work is different
ALICE_OWN = '''
def fib(n):
    a, b = 0, 1
    while n > 0:
        a, b = b, a + b
        n -= 1
    return a
'''
BOB_OWN = '''
class Stack:
    def __init__(self):
        self.items = []
    def push(self, x):
        self.items.append(x)
    def pop(self):
        return self.items.pop()
'''
CARA_OWN = '''
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, n):
        if n % i == 0:
            return False
    return True
'''

SUBS = {
    "alice.py": TEMPLATE + ALICE_OWN,
    "bob.py": TEMPLATE + BOB_OWN,
    "cara.py": TEMPLATE + CARA_OWN,
}

def test_without_template_starter_code_causes_false_positives():
    assert len(compare_functions(SUBS)) > 0

def test_template_removes_false_positives():
    ex = template_ngrams(TEMPLATE)
    assert compare_functions(SUBS, exclude=ex) == []
    assert compare_batch(SUBS, threshold=0.8, exclude=ex)["flagged"] == []

def test_real_copying_still_caught_with_template():
    copied = '''
def biggest(xs):
    top = xs[0]
    for item in xs:
        if item > top:
            top = item
    return top
'''
    original = copied.replace("biggest", "find_max").replace("xs", "numbers").replace("top", "best").replace("item", "n")
    subs = dict(SUBS)
    subs["alice.py"] = TEMPLATE + original
    subs["bob.py"] = TEMPLATE + copied
    res = compare_functions(subs, exclude=template_ngrams(TEMPLATE))
    assert len(res) == 1 and {res[0]["a"], res[0]["b"]} == {"alice.py", "bob.py"}