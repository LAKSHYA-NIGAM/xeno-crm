"""
Campaign Multi-Touch Attribution Engine
Computes conversion revenue attribution across customer touchpoints using:
- First Touch (100% to first touchpoint)
- Last Touch (100% to converting touchpoint)
- Linear (Equal share to all touchpoints)
"""

from typing import List, Dict, Any


def calculate_attribution(
  touchpoints: List[str],
  conversion_value: float,
  model: str = 'linear',
) -> Dict[str, float]:
  if not touchpoints or conversion_value <= 0:
    return {}

  n = len(touchpoints)
  norm_model = (model or 'linear').lower()

  if norm_model == 'first_touch':
    return {touchpoints[0]: round(conversion_value, 2)}

  if norm_model == 'last_touch':
    return {touchpoints[-1]: round(conversion_value, 2)}

  # Default: Linear
  share = conversion_value / n
  attribution = {}
  for touch in touchpoints:
    attribution[touch] = round(attribution.get(touch, 0.0) + share, 2)

  return attribution
