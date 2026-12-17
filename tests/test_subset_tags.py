"""Tag-based filtering after selecting rows and columns."""

import unittest

from tablib import Dataset


class SubsetTagTests(unittest.TestCase):
    def test_projected_rows_keep_their_own_tags(self):
        data = Dataset(headers=['id', 'name'])
        data.append([1, 'Sam'], tags=['a', 'pending'])
        data.append([2, 'Sam'], tags=['b'])
        data.append([3, 'Lee'], tags=['a'])
        data.append([4, 'Kim'])

        result = data.subset(rows=[0, 1, 3], cols=['id'])

        self.assertEqual(result[:], [(1,), (2,), (4,)])
        self.assertEqual(result.filter('a')[:], [(1,)])
        self.assertEqual(result.filter('b')[:], [(2,)])
        self.assertEqual(result.filter('a').filter('pending')[:], [(1,)])
        self.assertEqual(result.filter('missing')[:], [])

    def test_equal_projected_values_keep_distinct_tags(self):
        data = Dataset(headers=['id', 'name'])
        data.append([1, 'Sam'], tags=['a'])
        data.append([2, 'Sam'], tags=['b'])

        result = data.subset(cols=['name'])

        self.assertEqual(result.filter('a')[:], [('Sam',)])
        self.assertEqual(result.filter('b')[:], [('Sam',)])
        self.assertEqual(result.filter('a').filter('b')[:], [])

    def test_subset_tags_are_independent(self):
        data = Dataset(headers=['id'])
        data.append([1], tags=['a'])

        result = data.subset(rows=[0])
        result._data[0].tags.append('b')

        self.assertEqual(data.filter('b')[:], [])
        self.assertEqual(result.filter('a')[:], [(1,)])
