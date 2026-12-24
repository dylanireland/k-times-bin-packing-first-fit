# Checks for the note "A lower bound for first fit applied to k copies of a list".
# Python 3.8 or later, no packages. The last line is CONFIRMED, or the program stops with an error.
#
#   1. the short lists in lists.json: first fit, the packing given there, and the bound by the total size
#   2. the lists of Section 2 (two copies), with the kinds of bins in Tables 2 and 3
#   3. the lists of Section 3 (k copies)
#   4. a complete search: for k = 2 and at most six items the ratio is never larger than 4/3
import json
import os
from collections import Counter
from fractions import Fraction
from itertools import permutations


def first_fit(D, k, S):
    """First fit for k copies of the list D and bins of capacity S.

    Returns the bins, each a list of pairs (item, copy), and the number of bins after each copy."""
    level, bins, after = [], [], []
    for copy in range(1, k + 1):
        for item, size in enumerate(D):
            for b, old in enumerate(level):
                if old + size <= S and all(item != other for other, _ in bins[b]):
                    break
            else:
                b = len(level)
                level.append(0)
                bins.append([])
            level[b] += size
            bins[b].append((item, copy))
        after.append(len(level))
    return bins, after


def check_packing(D, k, S, packing):
    """Every item in exactly k different bins, no bin above S. Returns the number of bins."""
    count = Counter()
    for content in packing:
        assert len(set(content)) == len(content)
        assert sum(D[item] for item in content) <= S
        count.update(content)
    assert all(count[item] == k for item in range(len(D)))
    return len(packing)


def least_by_size(D, k, S):
    """The total size of k copies divided by S, rounded up: no packing has fewer bins."""
    return -(-k * sum(D) // S)


# 1. short lists
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lists.json'), encoding='utf-8') as f:
    short = json.load(f)
for name, x in short.items():
    D, k, S = x['D'], x['k'], x['S']
    packing = [[i - 1 for i in content] for content in x['packing']]        # the items are numbered from 1 in the file
    best = check_packing(D, k, S, packing)
    assert best == least_by_size(D, k, S)
    bins, after = first_fit(D, k, S)
    assert after == x['bins after each copy']
    print('%-28s S = %4d, %2d items, k = %d: first fit %2d bins, optimum %2d, ratio %s = %.4f'
          % (name, S, len(D), k, after[-1], best, Fraction(after[-1], best), after[-1] / best))
ratio = {name: Fraction(x['bins after each copy'][-1], len(x['packing'])) for name, x in short.items()}
assert ratio['seven items'] == ratio['eight items (Wu)'] == ratio['twelve items'] == Fraction(7, 5) > Fraction(11, 8)

# 2. two copies, Section 2
S = 636
size = {'a': 49, 'b': 107, 'c': 160, 'M': 268, 'L': 319, 'H': 369}
assert size['a'] + size['M'] + size['L'] == size['b'] + size['c'] + size['H'] == S
amount = {'a': 180, 'b': 120, 'c': 120, 'M': 180, 'L': 180, 'H': 120}
kinds = {('a1',) * 12: 15, ('a2',) * 2 + ('b1',) * 5: 24, ('a2',) * 3 + ('c1',) * 3: 40, ('M1',) * 2 + ('a2',) * 2: 6,
         ('M1',) * 2: 84, ('L1',) + ('b2',) * 2: 60, ('L1', 'c2'): 120, ('H1',): 120, ('M2',) * 2: 90, ('L2',): 180, ('H2',): 120}
for n in (1, 2):
    names = [t for t in 'abcMLH' for _ in range(amount[t] * n)]
    D = [size[t] for t in names]
    where = {t: [i for i, s in enumerate(names) if s == t] for t in 'abcMLH'}
    full = [list(z) for z in zip(where['a'], where['M'], where['L'])] + [list(z) for z in zip(where['b'], where['c'], where['H'])]
    assert check_packing(D, 2, S, full + full) == least_by_size(D, 2, S) == 600 * n
    bins, after = first_fit(D, 2, S)
    assert after == [469 * n, 859 * n]
    found = Counter(tuple(sorted('%s%d' % (names[i], copy) for i, copy in content)) for content in bins)
    assert found == Counter({kind: number * n for kind, number in kinds.items()})
    print('two copies, n = %d: %d items, first fit %d + %d bins, optimum %d, ratio %s = %.4f'
          % (n, len(D), after[0], after[1] - after[0], 600 * n, Fraction(859, 600), 859 / 600))

# 3. k copies, Section 3
for h in range(5):
    N = 3 * 2 ** h
    S = 4 * N
    x = [N + 2 ** i for i in range(h + 1)]
    y = [2 * N - 2 ** i for i in range(h + 1)]
    z = 2 * N + 1
    D = [x[0]] * N + [y[0], x[0]] * N
    for i in range(1, h + 1):
        D += [y[i], x[i]] * (N // 2 ** (i - 1))
    D += [z] * N
    where = {s: [i for i, t in enumerate(D) if t == s] for s in set(D)}
    full = [list(t) for t in zip(where[y[0]], where[z])]
    for i in range(1, h + 1):
        full += [[where[x[i - 1]][2 * j], where[x[i - 1]][2 * j + 1], where[y[i]][j]] for j in range(N // 2 ** (i - 1))]
    full += [where[x[h]][:3], where[x[h]][3:]]
    assert all(sum(D[i] for i in content) == S for content in full)
    assert check_packing(D, 1, S, full) == 3 * N - 4
    most = 8 if h < 4 else 5
    bins, after = first_fit(D, most, S)
    for k in range(1, most + 1):
        assert after[k - 1] == (4 * N - 6) * k + N // 3
        assert least_by_size(D, k, S) == (3 * N - 4) * k
    print('k copies, N = %2d, S = %3d: %3d items, first fit %d k + %d bins, optimum %d k, for k = 2, 3, 4: %s'
          % (N, S, len(D), 4 * N - 6, N // 3, 3 * N - 4, ', '.join('%.4f' % (after[k - 1] / ((3 * N - 4) * k)) for k in (2, 3, 4))))
print('limits 4/3 + 1/(9k) for k = 2, ..., 6:', ', '.join(str(Fraction(4, 3) + Fraction(1, 9 * k)) for k in range(2, 7)))

# 4. complete search for k = 2 and at most six items.
# First fit and the optimum depend only on the family of the sets of items that fit into a bin together. Every such family for
# at most six items comes from integer sizes up to 1, 2, 3, 5, 9 for n = 2, ..., 6 (a known fact about threshold functions).
# As a check, the number of families up to the names of the items is compared with the known numbers (OEIS A000617).
largest = {2: 1, 3: 2, 4: 3, 5: 5, 6: 9}
known = {2: 5, 3: 10, 4: 27, 5: 119, 6: 1113}


def families(n):
    found = {}
    order = range(1 << n)

    def go(w):
        if len(w) == n:
            total = [sum(w[i] for i in range(n) if A >> i & 1) for A in order]
            family = 0
            ranked = sorted(order, key=total.__getitem__)
            for pos, A in enumerate(ranked):
                family |= 1 << A
                if pos + 1 == len(ranked) or total[ranked[pos + 1]] > total[A]:
                    found.setdefault(family, (total[A], tuple(w)))
            return
        for v in range(w[-1] if w else largest[n], -1, -1):
            go(w + [v])
    go([])
    return found


def two_copies(fits, order):
    bins = []
    for _ in (1, 2):
        for i in order:
            for b, content in enumerate(bins):
                if not content >> i & 1 and fits[content | 1 << i]:
                    bins[b] = content | 1 << i
                    break
            else:
                bins.append(1 << i)
    return len(bins)


def can_pack(sets, need, bins):
    """Can bins sets of the list contain every item i at least need[i] times?"""
    i = max(range(len(need)), key=need.__getitem__)
    if need[i] <= 0:
        return True
    if need[i] > bins:
        return False
    return any(can_pack(sets, [m - (A >> j & 1) for j, m in enumerate(need)], bins - 1) for A in sets if A >> i & 1)


for n in range(2, 7):
    all_families = families(n)
    assert len(all_families) + 1 == known[n]                # plus the empty family
    orders = list(permutations(range(n)))
    tested, best = 0, Fraction(1)
    for family, (S, w) in all_families.items():
        if max(w) > S:
            continue                                        # some item does not fit into a bin at all
        tested += 1
        fits = [family >> A & 1 for A in range(1 << n)]
        sets = [A for A in range(1 << n) if fits[A] and not any(fits[A | 1 << i] for i in range(n) if not A >> i & 1)]
        most = max(two_copies(fits, order) for order in orders)
        least = 2
        while Fraction(most, least) > best and not can_pack(sets, [2] * n, least):
            least += 1
        best = max(best, Fraction(most, least))
    print('complete search, %d items: %4d families, %d orders each, largest ratio %s' % (n, tested, len(orders), best))
    assert best <= Fraction(4, 3)
print('CONFIRMED')
