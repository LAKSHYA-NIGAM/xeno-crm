import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.email_bounce_handler import EmailSuppressionManager


class TestEmailBounceHandler(unittest.TestCase):
    def test_immediate_suppression_on_hard_bounce(self):
        manager = EmailSuppressionManager()
        res = manager.process_bounce('baduser@invalid-domain.com', '5.1.1')
        self.assertEqual(res['bounce_type'], 'HARD_BOUNCE')
        self.assertTrue(res['is_suppressed'])
        self.assertTrue(manager.is_email_suppressed('baduser@invalid-domain.com'))

    def test_soft_bounce_suppression_after_three_attempts(self):
        manager = EmailSuppressionManager()
        email = 'mailboxfull@example.com'

        # Attempt 1 & 2: not suppressed
        r1 = manager.process_bounce(email, '4.2.2')
        self.assertFalse(r1['is_suppressed'])
        r2 = manager.process_bounce(email, '4.2.2')
        self.assertFalse(r2['is_suppressed'])

        # Attempt 3: suppressed
        r3 = manager.process_bounce(email, '4.2.2')
        self.assertTrue(r3['is_suppressed'])
        self.assertTrue(manager.is_email_suppressed(email))


if __name__ == '__main__':
    unittest.main()
