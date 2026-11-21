import unittest
from app.services.audience_filter import AudienceFilterEngine


class TestAudienceFilterEngine(unittest.TestCase):
    def setUp(self):
        self.customers = [
            {
                "id": "c1",
                "name": "Alice Johnson",
                "total_spend": 1500.0,
                "order_count": 8,
                "loyalty_tier": "VIP",
                "tags": ["repeat", "high_value"],
                "metrics": {"inactive_days": 10}
            },
            {
                "id": "c2",
                "name": "Bob Smith",
                "total_spend": 350.0,
                "order_count": 2,
                "loyalty_tier": "Standard",
                "tags": ["new"],
                "metrics": {"inactive_days": 45}
            },
            {
                "id": "c3",
                "name": "Charlie Lee",
                "total_spend": 2200.0,
                "order_count": 4,
                "loyalty_tier": "Gold",
                "tags": ["high_value", "corporate"],
                "metrics": {"inactive_days": 5}
            }
        ]

    def test_single_condition_greater_than(self):
        rule = {"field": "total_spend", "operator": "gte", "value": 1000.0}
        matched = AudienceFilterEngine.filter_customers(rule, self.customers)
        self.assertEqual(len(matched), 2)
        self.assertEqual({c["id"] for c in matched}, {"c1", "c3"})

    def test_nested_field_comparison(self):
        rule = {"field": "metrics.inactive_days", "operator": "lt", "value": 30}
        matched = AudienceFilterEngine.filter_customers(rule, self.customers)
        self.assertEqual(len(matched), 2)
        self.assertEqual({c["id"] for c in matched}, {"c1", "c3"})

    def test_tag_membership_operator(self):
        rule = {"field": "tags", "operator": "has_tag", "value": "corporate"}
        matched = AudienceFilterEngine.filter_customers(rule, self.customers)
        self.assertEqual(len(matched), 1)
        self.assertEqual(matched[0]["id"], "c3")

    def test_nested_combinator_and_or(self):
        rule = {
            "combinator": "AND",
            "rules": [
                {"field": "total_spend", "operator": "gt", "value": 300.0},
                {
                    "combinator": "OR",
                    "rules": [
                        {"field": "loyalty_tier", "operator": "eq", "value": "VIP"},
                        {"field": "metrics.inactive_days", "operator": "gte", "value": 40}
                    ]
                }
            ]
        }
        matched = AudienceFilterEngine.filter_customers(rule, self.customers)
        # c1 has spend > 300 and tier VIP -> matches
        # c2 has spend > 300 and inactive_days >= 40 -> matches
        # c3 has spend > 300 but neither VIP nor inactive >= 40 -> fails
        self.assertEqual(len(matched), 2)
        self.assertEqual({c["id"] for c in matched}, {"c1", "c2"})

    def test_not_combinator(self):
        rule = {
            "combinator": "NOT",
            "rules": [
                {"field": "loyalty_tier", "operator": "eq", "value": "Standard"}
            ]
        }
        matched = AudienceFilterEngine.filter_customers(rule, self.customers)
        self.assertEqual(len(matched), 2)
        self.assertEqual({c["id"] for c in matched}, {"c1", "c3"})


if __name__ == "__main__":
    unittest.main()
