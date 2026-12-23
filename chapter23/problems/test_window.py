import unittest
from q389 import window_counts

class TestWindow(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(window_counts([], 3), [])

    def test_boundary(self):
        self.assertEqual(window_counts([1, 4], 3), [1, 1])

    def test_invalid_width(self):
        with self.assertRaises(ValueError):
            window_counts([1], 0)

if __name__ == '__main__':
    unittest.main()
