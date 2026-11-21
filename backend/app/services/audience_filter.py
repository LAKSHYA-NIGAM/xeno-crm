"""
Audience Rule Evaluator Engine
Parses and evaluates recursive JSON boolean expressions (AND, OR, NOT)
and comparison operators across customer profiles.
"""

from typing import Any, Dict, List


class AudienceFilterEngine:
    OPERATORS = {
        "eq": lambda val, target: val == target,
        "neq": lambda val, target: val != target,
        "gt": lambda val, target: val is not None and val > target,
        "gte": lambda val, target: val is not None and val >= target,
        "lt": lambda val, target: val is not None and val < target,
        "lte": lambda val, target: val is not None and val <= target,
        "in": lambda val, target: val in target if hasattr(target, "__contains__") else False,
        "contains": lambda val, target: target.lower() in str(val).lower() if val is not None else False,
        "has_tag": lambda val, target: target in val if isinstance(val, (list, set)) else False,
    }

    @classmethod
    def evaluate_condition(cls, condition: Dict[str, Any], customer: Dict[str, Any]) -> bool:
        field = condition.get("field")
        op = condition.get("operator", "eq")
        target = condition.get("value")

        if not field or op not in cls.OPERATORS:
            return False

        # Support dotted nested access e.g. "metrics.total_spend"
        val = customer
        for part in field.split("."):
            if isinstance(val, dict):
                val = val.get(part)
            else:
                val = None
                break

        return cls.OPERATORS[op](val, target)

    @classmethod
    def evaluate_rule(cls, rule: Dict[str, Any], customer: Dict[str, Any]) -> bool:
        """
        Recursively evaluates a boolean rule tree.
        Example rule:
        {
            "combinator": "AND",
            "rules": [
                {"field": "total_spend", "operator": "gte", "value": 1000},
                {"combinator": "OR", "rules": [
                    {"field": "loyalty_tier", "operator": "eq", "value": "VIP"},
                    {"field": "order_count", "operator": "gte", "value": 5}
                ]}
            ]
        }
        """
        if not rule:
            return True

        # Leaf condition
        if "field" in rule:
            return cls.evaluate_condition(rule, customer)

        combinator = rule.get("combinator", "AND").upper()
        subrules = rule.get("rules", [])

        if not subrules:
            return True

        if combinator == "AND":
            return all(cls.evaluate_rule(sub, customer) for sub in subrules)
        elif combinator == "OR":
            return any(cls.evaluate_rule(sub, customer) for sub in subrules)
        elif combinator == "NOT":
            return not all(cls.evaluate_rule(sub, customer) for sub in subrules)

        return False

    @classmethod
    def filter_customers(cls, rule: Dict[str, Any], customers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filters a list of customer objects matching the rule tree."""
        return [c for c in customers if cls.evaluate_rule(rule, c)]
