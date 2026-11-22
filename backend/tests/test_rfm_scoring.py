import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.rfm_scoring import calculate_rfm_score


class TestRfmScoring(unittest.TestCase):
    def test_champions_segment(self):
        # 10 days ago, 12 orders, $1500 spend -> 555
        res = calculate_rfm_score(10, 12, 1500.0)
        self.assertEqual(res['rfm_code'], '555')
        self.assertEqual(res['segment'], 'CHAMPIONS')
        self.assertFalse(res['is_churn_risk'])

    def test_at_risk_segment(self):
        # 200 days ago (r=1), 8 orders (f=4), $600 spend (m=4) -> 144
        res = calculate_rfm_score(200, 8, 600.0)
        self.assertEqual(res['segment'], 'AT_RISK')
        self.assertTrue(res['is_churn_risk'])

    def test_lost_segment(self):
        # 300 days ago, 1 order, $20 spend -> 111
        res = calculate_rfm_score(300, 1, 20.0)
        self.assertEqual(res['rfm_code'], '111')
        self.assertEqual(res['segment'], 'LOST')
        self.assertTrue(res['is_churn_risk'])


if __name__ == '__main__':
    unittest.main()
