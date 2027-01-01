# A lower bound for first fit applied to k copies of a list

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

In 2023 D. K. Baghel and E. Segal-Halevi, later with A. Ravsky, asked how well a simple rule packs things into
bins if everything has to be packed k times [1]. They conjectured that for k > 1 the rule never needs more than
1.375 times the least number of bins. Ken Wu refuted this for k = 2 on [10 December
2026](https://kenwu.is-a.dev/lab/first-fit-twice-ratio/) [3]. The note in this repository,
[paper.tex](paper.tex), does not claim the refutation. It proves larger lower bounds, for k = 2 and for every k.

The paper is on Hexagon: [hexagon:2612.10715](https://hexagonmath.org/2612.10715).

## The problem

There is a list of items with sizes, and there are bins that all have the same capacity. Every item has to be
packed k times, into k different bins. The aim is to use few bins.

One use is sharing electricity. The items are households, their sizes are what they need, and the capacity is
the supply, which is too small for all households at once. A bin is a set of households that can be connected at
the same time. If every bin gets the same share of the day, then few bins mean a lot of time for everybody.

The rule is called first fit. Go through the list from the beginning to the end, and do this k times. Put
every item into the first bin that has enough room and does not contain this item yet. If there is no such bin,
open a new one.

## An example

The capacity is 21, k = 2, and the list is 4, 5, 6, 7, 8, 12, 10. First fit makes seven bins:

| Bin | From the first round | From the second round |
| --- | --- | --- |
| 1 | 4, 5, 6 | |
| 2 | 7, 8 | 4 |
| 3 | 12 | 5 |
| 4 | 10 | 6 |
| 5 | | 7, 8 |
| 6 | | 12 |
| 7 | | 10 |

Five bins are enough: 12 + 5 + 4, 10 + 7 + 4, 8 + 7 + 6, 10 + 6 + 5 and 12 + 8. Every item is in exactly two of
them. So first fit needs 7/5 = 1.4 times the least number of bins. No shorter list has a ratio above 1.375 for
k = 2, as a complete search shows. The first counterexample, by Ken Wu, has eight items and the same ratio.

## The bounds

| k | the ratio can be at least | upper bound from [1], apart from 3k more bins |
| --- | --- | --- |
| 2 | 859/600 = 1.4317 | 1.6 |
| 3 | 37/27 = 1.3704 | 1.5667 |
| 4 | 49/36 = 1.3611 | 1.55 |
| every k | 4/3 + 1/(9k) | 3/2 + 1/(5k) |

The ratio is the number of bins of first fit divided by the least number of bins. The first column is proved in the
note, for lists with an arbitrarily large optimum. For k = 2 the lists there reach the bound, for the other k they
come as close to it as one likes.

For k = 2 the list has the six sizes 49, 107, 160, 268, 319 and 369, and the capacity is 636. The best packing
uses full bins 49 + 268 + 319 and 107 + 160 + 369. First fit needs 859 bins instead of 600, and one can follow it
by hand with a table of fourteen lines.

It is not known whether the ratio can be larger than 1.375 for k = 3 or any larger k.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes a few seconds. The last line has to be
CONFIRMED. The program runs first fit on the lists of the note, checks the packings, and goes through all lists
with at most six items for k = 2.

    python3 second_check.py

This program shares no code with the first one. It follows groups of equal bins, as the proofs do, for lists
with up to 9 * 10^14 items, and makes the search for six items in another way.
The short lists are in lists.json, where the items are numbered from 1.

The proofs of the bounds do not use the programs. That seven is the least number of items is a result of the
search.

## Earlier work

- Baghel, Ravsky and Segal-Halevi [1, 2] introduced the problem, gave the upper bounds in the table and a list with
  the ratio 11/8 = 1.375 for k = 2, and made the conjecture.
- Ken Wu [3] refuted the conjecture for k = 2 with the list 1, 3, 5, 6, 4, 7, 10, 9 and the capacity 18, and found by
  computation a family of long lists with the ratio 79/56 = 1.4107.
- For k = 1 the rule is the usual first fit algorithm. Its ratio is exactly 1.7 by a theorem of Dósa and Sgall [4].

After this note was published, ProgramComputer [5] gave another family for k = 2, on 29 December 2026. It has five
sizes and the capacity 83. First fit needs 34r bins instead of 24r for every r, so the ratio is 17/12 = 1.4167.

How the work was made is stated in the Acknowledgments of the note.

1. D. K. Baghel, A. Ravsky and E. Segal-Halevi, [k-times bin packing and its application to fair electricity
   distribution](https://arxiv.org/abs/2311.16742v3), in: *Algorithmic Game Theory (SAGT 2024)*, Lecture Notes in
   Computer Science 15156, 483-500.
2. D. K. Baghel, A. Ravsky and E. Segal-Halevi, [Time and supply fairness in electricity distribution using k-times
   bin packing](https://arxiv.org/abs/2605.12812v1), preprint, May 2026.
3. K. Wu, [First Fit run twice can use 7/5 of the optimal number of
   bins](https://kenwu.is-a.dev/lab/first-fit-twice-ratio/), web page, 10 December 2026.
4. G. Dósa and J. Sgall, [First Fit bin packing: a tight
   analysis](https://doi.org/10.4230/LIPIcs.STACS.2013.538), STACS 2013, LIPIcs 20, 538-549.
5. ProgramComputer, [First Fit on repeated lists can use 17 bins for every 12 optimal
   bins](https://github.com/ProgramComputer/open-math-research/tree/main/topics/first-fit-copies), GitHub repository,
   29 December 2026.

## License and citation

Programs and data: MIT License. Note and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
