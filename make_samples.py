"""Generate a test batch with KNOWN cheating patterns.  Usage: python make_samples.py"""
import os

OUT = "samples/batch"
os.makedirs(OUT, exist_ok=True)

FILES = {}

# --- alice: original work --------------------------------------------------
FILES["alice.py"] = '''
def find_max(numbers):
    best = numbers[0]
    for n in numbers:
        if n > best:
            best = n
    return best

def count_words(text):
    counts = {}
    for word in text.lower().split():
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
    return counts

def is_palindrome(s):
    cleaned = [c.lower() for c in s if c.isalnum()]
    return cleaned == cleaned[::-1]
'''

# --- bob: independent work, different style --------------------------------
FILES["bob.py"] = '''
def find_max(items):
    if not items:
        return None
    return max(items)

def count_words(text):
    result = {}
    for w in text.split():
        result[w] = result.get(w, 0) + 1
    return result

def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True
'''

# --- cara: independent work, class based -------------------------------------
FILES["cara.py"] = '''
class TextTools:
    def __init__(self, text):
        self.text = text

    def words(self):
        return [w for w in self.text.split() if w]

    def longest(self):
        longest = ""
        for w in self.words():
            if len(w) > len(longest):
                longest = w
        return longest

    def reverse(self):
        out = ""
        for ch in self.text:
            out = ch + out
        return out
'''

# --- dan: FULL COPY of alice, every name changed ------------------------------
FILES["dan.py"] = '''
def biggest(values):
    top = values[0]
    for v in values:
        if v > top:
            top = v
    return top

def tally(sentence):
    freq = {}
    for token in sentence.lower().split():
        if token in freq:
            freq[token] += 1
        else:
            freq[token] = 1
    return freq

def mirror_check(txt):
    chars = [ch.lower() for ch in txt if ch.isalnum()]
    return chars == chars[::-1]
'''

# --- eve: mostly her own work, but pasted alice's find_max (renamed) ----------
FILES["eve.py"] = '''
import random

class Deck:
    def __init__(self):
        self.cards = list(range(52))

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, n):
        hand = self.cards[:n]
        self.cards = self.cards[n:]
        return hand

def largest(xs):
    m = xs[0]
    for x in xs:
        if x > m:
            m = x
    return m
'''

# --- finn: alice's find_max rewritten with a while loop (known weak spot) ------
FILES["finn.py"] = '''
def find_max(numbers):
    best = numbers[0]
    i = 1
    while i < len(numbers):
        if numbers[i] > best:
            best = numbers[i]
        i += 1
    return best

def count_words(text):
    words = text.split()
    unique = set(words)
    return {u: words.count(u) for u in unique}
'''

# --- gina, hari: independent --------------------------------------------------
FILES["gina.py"] = '''
def fibonacci(n):
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True
'''

FILES["hari.py"] = '''
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left, right = merge_sort(arr[:mid]), merge_sort(arr[mid:])
    out = []
    while left and right:
        out.append(left.pop(0) if left[0] <= right[0] else right.pop(0))
    return out + left + right
'''

for name, src in FILES.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(src.lstrip("\n"))
print(f"wrote {len(FILES)} files to {OUT}/")