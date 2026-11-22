"""
Recency, Frequency, Monetary (RFM) Scoring Engine
Scores customers on a 1-5 scale across:
- Recency (days since last purchase)
- Frequency (total orders placed)
- Monetary (total spend amount)
and assigns behavioral customer segments (Champions, Loyal, At Risk, Lost).
"""

from typing import Dict, Any


def calculate_rfm_score(
  days_since_last_purchase: int,
  total_orders: int,
  total_spend: float,
) -> Dict[str, Any]:
  # 1. Recency Score (Lower days is better)
  r_days = max(0, int(days_since_last_purchase))
  if r_days <= 30:
    r_score = 5
  elif r_days <= 60:
    r_score = 4
  elif r_days <= 90:
    r_score = 3
  elif r_days <= 180:
    r_score = 2
  else:
    r_score = 1

  # 2. Frequency Score (Higher orders is better)
  f_orders = max(0, int(total_orders))
  if f_orders >= 10:
    f_score = 5
  elif f_orders >= 6:
    f_score = 4
  elif f_orders >= 3:
    f_score = 3
  elif f_orders >= 2:
    f_score = 2
  else:
    f_score = 1

  # 3. Monetary Score (Higher spend is better)
  m_spend = max(0.0, float(total_spend))
  if m_spend >= 1000:
    m_score = 5
  elif m_spend >= 500:
    m_score = 4
  elif m_spend >= 250:
    m_score = 3
  elif m_spend >= 100:
    m_score = 2
  else:
    m_score = 1

  rfm_composite = f"{r_score}{f_score}{m_score}"
  avg_score = (r_score + f_score + m_score) / 3.0

  if r_score >= 4 and f_score >= 4:
    segment = 'CHAMPIONS'
  elif r_score >= 3 and f_score >= 3:
    segment = 'LOYAL_CUSTOMERS'
  elif r_score <= 2 and f_score >= 3:
    segment = 'AT_RISK'
  elif r_score <= 2 and f_score <= 2:
    segment = 'LOST'
  else:
    segment = 'POTENTIAL_LOYALIST'

  return {
    'r_score': r_score,
    'f_score': f_score,
    'm_score': m_score,
    'rfm_code': rfm_composite,
    'avg_score': round(avg_score, 2),
    'segment': segment,
    'is_churn_risk': segment in ('AT_RISK', 'LOST'),
  }
