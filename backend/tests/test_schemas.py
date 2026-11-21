import sys
import os
import unittest
from datetime import date, datetime
import uuid
from pydantic import ValidationError

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.schemas.order import OrderCreate
from app.schemas.segment import SegmentCreate
from app.schemas.campaign import CampaignCreate


class TestCRMValidationSchemas(unittest.TestCase):
    def test_customer_create_valid(self):
        data = {
            "first_name": "Priya",
            "last_name": "Sharma",
            "email": "priya.sharma@example.com",
            "phone": "+919876543210",
            "city": "Mumbai",
            "signup_date": date(2025, 1, 15),
            "preferred_channel": "whatsapp"
        }
        customer = CustomerCreate(**data)
        self.assertEqual(customer.first_name, "Priya")
        self.assertEqual(customer.preferred_channel, "whatsapp")

    def test_customer_create_missing_required_fields_fails(self):
        with self.assertRaises(ValidationError):
            CustomerCreate(first_name="Priya")

    def test_customer_update_partial_fields(self):
        update = CustomerUpdate(city="Bangalore", preferred_channel="email")
        self.assertEqual(update.city, "Bangalore")
        self.assertIsNone(update.first_name)

    def test_order_create_valid(self):
        data = {
            "customer_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "amount": 2499.50,
            "order_date": datetime(2025, 3, 10, 14, 30),
            "status": "completed",
            "category": "Skincare",
            "channel": "online"
        }
        order = OrderCreate(**data)
        self.assertEqual(order.amount, 2499.50)
        self.assertEqual(order.category, "Skincare")
        self.assertEqual(order.channel, "online")

    def test_segment_create_valid_json_rules(self):
        rules = {
            "conditions": [
                {"field": "total_spend", "operator": ">=", "value": 5000},
                {"field": "city", "operator": "==", "value": "Delhi"}
            ],
            "combinator": "AND"
        }
        segment = SegmentCreate(
            name="Delhi High Spenders",
            description="Customers residing in Delhi with total spend >= 5000",
            rule_json=rules
        )
        self.assertEqual(segment.name, "Delhi High Spenders")
        self.assertEqual(segment.rule_json["combinator"], "AND")

    def test_campaign_create_valid(self):
        data = {
            "name": "Summer Glow Flash Sale",
            "objective": "Boost hydration serum repeat purchases by 25%",
            "segment_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "channel": "whatsapp",
            "message_template": "Hi {{first_name}}, get 20% off on all Elara serums today!"
        }
        campaign = CampaignCreate(**data)
        self.assertEqual(campaign.channel, "whatsapp")
        self.assertIn("{{first_name}}", campaign.message_template)
        self.assertEqual(campaign.objective, "Boost hydration serum repeat purchases by 25%")


if __name__ == "__main__":
    unittest.main()
