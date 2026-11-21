import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.segmentation import build_segment_query


class TestSegmentationQueryBuilder(unittest.TestCase):
    def test_build_query_empty_rules(self):
        query = build_segment_query({})
        sql_str = str(query)
        self.assertIn("FROM customers", sql_str)

    def test_build_query_spend_filters(self):
        rules = {
            "total_spend_gt": 1000,
            "total_spend_lt": 5000
        }
        query = build_segment_query(rules)
        sql_str = str(query)
        self.assertIn("customers.total_spend >", sql_str)
        self.assertIn("customers.total_spend <", sql_str)

    def test_build_query_order_count_filters(self):
        rules = {
            "order_count_gte": 2,
            "order_count_lte": 10
        }
        query = build_segment_query(rules)
        sql_str = str(query)
        self.assertIn("customers.order_count >=", sql_str)
        self.assertIn("customers.order_count <=", sql_str)

    def test_build_query_city_and_channel_filter(self):
        rules = {
            "cities": ["Delhi", "Mumbai"],
            "preferred_channels": ["whatsapp"]
        }
        query = build_segment_query(rules)
        sql_str = str(query)
        self.assertIn("customers.city IN", sql_str)
        self.assertIn("customers.preferred_channel IN", sql_str)

    def test_build_query_category_filter_joins_orders(self):
        rules = {
            "category": "Skincare"
        }
        query = build_segment_query(rules)
        sql_str = str(query)
        self.assertIn("orders", sql_str.lower())


if __name__ == "__main__":
    unittest.main()
