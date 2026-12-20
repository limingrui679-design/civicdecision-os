"""Small cases calculated without the full-county solver."""

import unittest
from itertools import combinations

import study


class Choices(unittest.TestCase):
    def test_nearest_once(self):
        distances = {"a": {"x": 0, "y": 1800000}, "b": {"x": 1700000, "y": 1800000, "z": 1800000}}
        got = study.curve(("a", "b"), distances, {"x": 3, "y": 8, "z": 5}, {"x", "y"})
        self.assertEqual(dict(got), {1500000: [3, 3], 1800000: [13, 8]})

    def test_every_pair_against_direct_totals(self):
        a, b = study.FIXED
        ids = (a, b, "c", "d")
        pt = study.LOW
        w = dict(zip(ids, (1, 2, 3, 4), strict=True))
        route = {a: {a: 0, "c": pt + 1}, b: {b: 0, "d": pt + 2}, "c": {"c": 0}, "d": {"d": 0}}
        keys, gaps, _, loss, _, _ = study.search(route, w, {a, "c"})
        self.assertEqual(keys, list(combinations(ids, 2)))

        def scores(pair, d):
            hit = {i for i in ids if any(route[j].get(i, study.HIGH + 1) <= d for j in pair)}
            return tuple(sum(w[i] for i in hit & g) for g in ({a, "c"}, {b, "d"}))

        for k, p in enumerate(keys):
            limits = range(pt, pt + 3)
            self.assertEqual(
                gaps[k],
                max(max(sum(scores(q, t)) for q in keys) - sum(scores(p, t)) for t in limits),
            )
            self.assertEqual(
                loss[k],
                tuple(
                    max([0] + [scores((a, b), t)[j] - scores(p, t)[j] for t in limits])
                    for j in (0, 1)
                ),
            )
        self.assertEqual(gaps[0], 4)


if __name__ == "__main__":
    unittest.main()
