import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.campaign_attribution import calculate_attribution


class TestCampaignAttribution(unittest.TestCase):
    def test_linear_attribution(self):
        touches = ['Google Ads', 'Email Newsletter', 'Retargeting']
        res = calculate_attribution(touches, 300.0, model='linear')
        self.assertEqual(res['Google Ads'], 100.0)
        self.assertEqual(res['Email Newsletter'], 100.0)
        self.assertEqual(res['Retargeting'], 100.0)

    def test_first_and_last_touch(self):
        touches = ['SEO Blog', 'LinkedIn', 'Webinar']
        first = calculate_attribution(touches, 500.0, model='first_touch')
        self.assertEqual(first, {'SEO Blog': 500.0})

        last = calculate_attribution(touches, 500.0, model='last_touch')
        self.assertEqual(last, {'Webinar': 500.0})


if __name__ == '__main__':
    unittest.main()
