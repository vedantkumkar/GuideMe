import unittest

from measure import desktop_edges, placement, score


class MeasurementTest(unittest.TestCase):
    def test_negative_origin_and_crop(self):
        frame = dict(edges_in_crop=[1, 2, 21, 12], monitor_origin=[-1920, 0],
                     crop_offset_on_monitor=[100, 200])
        self.assertEqual(desktop_edges(frame), [-1819, 202, -1799, 212])

    def test_edge_limit_despite_high_iou(self):
        result = placement([0, 0, 200, 100], [6, 0, 200, 100])
        self.assertGreater(result["iou"], 0.8)
        self.assertFalse(result["aligned"])

    def test_iou_limit_despite_small_edge_error(self):
        self.assertFalse(placement([0, 0, 10, 10], [2, 2, 10, 10])["aligned"])

    def test_equal_threshold_is_inclusive(self):
        self.assertTrue(placement([0, 0, 20, 20], [4, 0, 20, 20])["aligned"])

    def test_tolerance_cap(self):
        self.assertEqual(placement([0, 0, 400, 800], [0, 0, 400, 800])["tolerance_px"], 10)

    def test_unlabeled_is_unscorable(self):
        with self.assertRaises(ValueError):
            score({})

    def test_degenerate_reference(self):
        with self.assertRaises(ValueError):
            desktop_edges(dict(edges_in_crop=[1, 2, 1, 9], monitor_origin=[0, 0], crop_offset_on_monitor=[0, 0]))
