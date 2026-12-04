from app.normalizer import normalize

ORIGINAL = '''
def find_max(numbers):
    """Return the largest item."""
    best = numbers[0]
    for n in numbers:
        if n > best:
            best = n
    return best
'''

RENAMED = '''
# totally different names and constants
def biggest(xs):
    top = xs[0]
    for item in xs:
        if item > top:
            top = item
    return top
'''

DIFFERENT = '''
def total(xs):
    s = 0
    while xs:
        s += xs.pop()
    return s
'''

def test_renaming_does_not_change_structure():
    assert normalize(ORIGINAL) == normalize(RENAMED)

def test_different_logic_differs():
    assert normalize(ORIGINAL) != normalize(DIFFERENT)