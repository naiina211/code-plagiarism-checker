from app.similarity import compare_two, similarity_matrix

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

def test_renamed_copy_scores_high():
    assert compare_two(ORIGINAL, RENAMED) > 0.99

def test_unrelated_scores_low():
    assert compare_two(ORIGINAL, UNRELATED) < 0.3

def test_matrix_shape_and_diagonal():
    m = similarity_matrix([ORIGINAL, RENAMED, UNRELATED])
    assert len(m) == 3 and all(abs(m[i][i] - 1) < 1e-9 for i in range(3))