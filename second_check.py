# Second check for the note "A lower bound for first fit applied to k copies of a list", written without the code of verify.py.
# Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
#
#   A. both parts of Theorem 1.1 for large lists: first fit works on groups of equal bins, as in the proofs
#   B. the short lists in lists.json, with a search for the optimum that does not use the total size
#   C. for k = 2 and at most six items the ratio is never larger than 4/3. Here the program goes through all families of sets of
#      items that are closed under leaving out an item and under replacing an item by a smaller one, and that pass one more test
import json
from fractions import Fraction
from itertools import permutations
from pathlib import Path


# A. A group is [number of bins, free room, sizes of the items in each of these bins]; groups are in the order of opening.
def pour(groups, size, items, S):
    """First fit for a number of different items of one size, one after the other."""
    new = []
    for number, room, inside in groups:
        fit = room // size
        if items and fit:
            assert size not in inside               # so an item never meets its own copy
            use = min(number, items // fit)
            if use:
                new.append([use, room - fit * size, inside + [size] * fit])
                number -= use
                items -= use * fit
            if number and items:                    # one more bin gets the items that are left, fewer than fit
                assert items < fit
                new.append([1, room - items * size, inside + [size] * items])
                number, items = number - 1, 0
        if number:
            new.append([number, room, inside])
    fit = S // size
    if items >= fit:
        new.append([items // fit, S - fit * size, [size] * fit])
    if items % fit:
        new.append([1, S - items % fit * size, [size] * (items % fit)])
    return new


def pour_pairs(groups, y, x, times, S, smallest):
    """The items y, x, y, x, ... One pair opens one bin, closes it and changes nothing else. So all other pairs do the same."""
    new = pour(pour(groups, y, 1, S), x, 1, S)
    assert new[:-1] == groups and new[-1] == [1, S - y - x, [y, x]] and S - y - x < smallest
    new[-1][0] = times
    return new


def number(groups):
    return sum(g[0] for g in groups)


blocks = [(49, 180), (107, 120), (160, 120), (268, 180), (319, 180), (369, 120)]
patterns = [((49, 268, 319), 180), ((107, 160, 369), 120)]
assert all(sum(p) == 636 for p, _ in patterns)
assert {s: a for s, a in blocks} == {s: a for p, a in patterns for s in p}
for n in (1, 2, 3, 1000, 10 ** 12):
    groups, seen = [], []
    for copy in range(2):
        for s, a in blocks:
            groups = pour(groups, s, a * n, 636)
        seen.append(number(groups))
    optimum = 2 * n * sum(a for _, a in patterns)
    assert seen == [469 * n, 859 * n] and optimum == 600 * n
print('two copies: 469n and 859n bins, optimum 600n, for n = 1, 2, 3, 1000 and 10^12; the groups for n = 1:')
groups = []
for copy in range(2):
    for s, a in blocks:
        groups = pour(groups, s, a, 636)
for amount, room, inside in groups:
    print('   %3d bins with %s, room %d' % (amount, ' + '.join('%d x %d' % (inside.count(s), s) for s in sorted(set(inside), key=inside.index)), room))

for h in range(25):
    N = 3 * 2 ** h
    S = 4 * N
    x, y, z = [N + 2 ** i for i in range(h + 1)], [2 * N - 2 ** i for i in range(h + 1)], 2 * N + 1
    pairs = [N] + [N // 2 ** (i - 1) for i in range(1, h + 1)]
    # one copy of D fills 3N - 4 bins: N times y_0 + z, then x_(i-1) + x_(i-1) + y_i, and twice x_h + x_h + x_h
    items = {}
    for s, a in [(x[0], N), (z, N)] + list(zip(x, pairs)) + list(zip(y, pairs)):
        items[s] = items.get(s, 0) + a
    packing = [((y[0], z), N)] + [((x[i - 1], x[i - 1], y[i]), pairs[i]) for i in range(1, h + 1)] + [((x[h],) * 3, 2)]
    packed = {}
    for p, a in packing:
        assert sum(p) == S
        for s in p:
            packed[s] = packed.get(s, 0) + a
    assert packed == items and sum(a for _, a in packing) == 3 * N - 4
    groups = []
    for k in range(1, 21):
        groups = pour(groups, x[0], N, S)
        for i in range(h + 1):
            groups = pour_pairs(groups, y[i], x[i], pairs[i], S, x[0])
        groups = pour(groups, z, N, S)
        assert number(groups) == (4 * N - 6) * k + N // 3
        assert [g for g in groups if g[1] >= x[0]] == [[N, 2 * N - 1, [z]]]       # the only open bins
print('k copies: (4N - 6)k + N/3 bins, optimum (3N - 4)k, for N = 3 * 2^h with h < 25 and k <= 20')
for k in (2, 3, 4, 5):
    r = Fraction((4 * N - 6) * k + N // 3, (3 * N - 4) * k)
    limit = Fraction(12 * k + 1, 9 * k)
    assert r < limit and limit - r < Fraction(1, 10 ** 7) and limit == Fraction(4, 3) + Fraction(1, 9 * k)
    print('   k = %d: ratio for h = 24 is %.8f, limit %s = %.8f, upper bound %s' % (k, r, limit, limit, Fraction(3, 2) + Fraction(1, 5 * k)))


# B and C
def table_of(family, n):
    """after[c][i]: the content of a bin with content c when item i is added, or None if this is not allowed"""
    return [[c | 1 << i if not c >> i & 1 and family >> (c | 1 << i) & 1 else None for i in range(n)] for c in range(1 << n)]


def first_fit_twice(after, order):
    bins = [0] * (2 * len(order))                   # empty bins at the end are the new ones
    for i in order + order:
        b = 0
        while after[bins[b]][i] is None:
            b += 1
        bins[b] = after[bins[b]][i]
    return len(bins) - bins.count(0)


def optimum_twice(after, n):
    """Least number of bins for two copies: layer by layer, always packing a copy of the first item that still needs one."""
    full = [c for c in range(1 << n) if (c == 0 or any(after[c ^ 1 << i][i] == c for i in range(n) if c >> i & 1))
            and all(after[c][i] is None for i in range(n))]
    layer, steps = {(2,) * n}, 0
    while (0,) * n not in layer:
        steps += 1
        following = set()
        for need in layer:
            first = next(i for i, m in enumerate(need) if m)
            for c in full:
                if c >> first & 1:
                    following.add(tuple(m - 1 if m and c >> i & 1 else m for i, m in enumerate(need)))
        layer = following
    return steps


for name, data in json.loads(Path(__file__).with_name('lists.json').read_text(encoding='utf-8')).items():
    D, S, n = data['D'], data['S'], len(data['D'])
    after = [[None] * n for _ in range(1 << n)]
    for c in range(1 << n):
        total = sum(D[i] for i in range(n) if c >> i & 1)
        for i in range(n):
            if total + D[i] <= S and not c >> i & 1:
                after[c][i] = c | 1 << i
    used = first_fit_twice(after, tuple(range(n)))
    assert used == data['bins after each copy'][1]
    if n <= 8:
        assert optimum_twice(after, n) == len(data['packing'])
        print('%s: first fit %d bins, optimum %d (by search)' % (name, used, len(data['packing'])))

def possible(family, n):
    """False if two sets that fit and two sets that do not fit contain together every item equally often.

    Such a family does not come from sizes: the first two sets have a total size of at most 2S, the other two of more than 2S."""
    code = [sum(4 ** i for i in range(n) if c >> i & 1) for c in range(1 << n)]
    fit = [code[c] for c in range(1 << n) if family >> c & 1]
    rest = [code[c] for c in range(1 << n) if not family >> c & 1]
    twice = {a + b for a in fit for b in fit}
    return not any(a + b in twice for a in rest for b in rest)


for n in range(1, 7):
    # the items are sorted by size, item 0 is the smallest. A family is a bit mask over all sets.
    def before(c):
        smaller = [c ^ 1] if c & 1 else []
        return smaller + [c ^ 1 << i ^ 1 << (i - 1) for i in range(1, n) if c >> i & 1 and not c >> (i - 1) & 1]
    need = [sum(1 << b for b in set(before(c))) for c in range(1 << n)]
    todo, seen = [1], {1}                           # the family that contains only the empty set
    for family in todo:
        for c in range(1, 1 << n):
            if not family >> c & 1 and family & need[c] == need[c] and family | 1 << c not in seen:
                seen.add(family | 1 << c)
                todo.append(family | 1 << c)
    orders = list(permutations(range(n)))
    closed = [family for family in todo if family >> (1 << (n - 1)) & 1]    # the largest item fits into a bin, so every item does
    tested = [family for family in closed if possible(family, n)]
    best = Fraction(1)
    for family in tested:
        after = table_of(family, n)
        most = max(first_fit_twice(after, order) for order in orders)
        if most > 2 * best:                         # the optimum is at least 2
            best = max(best, Fraction(most, optimum_twice(after, n)))
    print('%d items: %4d closed families, %3d without a contradiction, largest ratio for two copies %s' % (n, len(closed), len(tested), best))
    assert best <= Fraction(4, 3)
print('CONFIRMED')
