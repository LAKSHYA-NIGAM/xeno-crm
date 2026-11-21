"""
Email Delivery Bounce Classifier & Suppression List Manager
Classifies SMTP delivery status codes into Hard Bounces (permanent 5.x.x errors)
vs Soft Bounces (transient 4.x.x errors) and manages email suppression lists.
"""

from typing import Dict, Any, Set

HARD_BOUNCE_CODES = {'5.1.1', '5.1.2', '5.1.3', '5.2.1', '5.4.1'}
SOFT_BOUNCE_CODES = {'4.2.2', '4.3.2', '4.4.1', '4.4.2'}


class EmailSuppressionManager:
  def __init__(self):
    self.suppression_list: Set[str] = set()
    self.soft_bounce_counts: Dict[str, int] = {}

  def process_bounce(self, email: str, smtp_status_code: str) -> Dict[str, Any]:
    if not email or '@' not in email:
      return {'suppressed': False, 'reason': 'Invalid email address'}

    clean_email = email.strip().lower()
    code = (smtp_status_code or '').strip()

    if code in HARD_BOUNCE_CODES or code.startswith('5.'):
      self.suppression_list.add(clean_email)
      return {
        'email': clean_email,
        'bounce_type': 'HARD_BOUNCE',
        'is_suppressed': True,
        'reason': f"Hard bounce ({code}): permanent mailbox error. Added to suppression list.",
      }

    if code in SOFT_BOUNCE_CODES or code.startswith('4.'):
      count = self.soft_bounce_counts.get(clean_email, 0) + 1
      self.soft_bounce_counts[clean_email] = count

      # Exceeding 3 consecutive soft bounces converts to suppression
      if count >= 3:
        self.suppression_list.add(clean_email)
        return {
          'email': clean_email,
          'bounce_type': 'SOFT_BOUNCE',
          'is_suppressed': True,
          'consecutive_count': count,
          'reason': f"Exceeded {count} soft bounces. Suppressed to protect sender reputation.",
        }

      return {
        'email': clean_email,
        'bounce_type': 'SOFT_BOUNCE',
        'is_suppressed': False,
        'consecutive_count': count,
        'reason': 'Temporary mailbox issue. Retry allowed.',
      }

    return {'email': clean_email, 'bounce_type': 'UNKNOWN', 'is_suppressed': False}

  def is_email_suppressed(self, email: str) -> bool:
    return email.strip().lower() in self.suppression_list if email else False
