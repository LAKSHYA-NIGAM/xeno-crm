import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.tenant_isolation import validate_tenant_access


class TestTenantIsolation(unittest.TestCase):
    def test_valid_same_tenant_access(self):
        res = validate_tenant_access(
            request_tenant_id='org_acme',
            user_tenant_id='org_acme',
            resource_tenant_id='org_acme',
        )
        self.assertTrue(res['allowed'])
        self.assertEqual(res['status_code'], 200)

    def test_forbids_cross_tenant_user_access(self):
        res = validate_tenant_access(
            request_tenant_id='org_beta',
            user_tenant_id='org_alpha',
            resource_tenant_id='org_beta',
        )
        self.assertFalse(res['allowed'])
        self.assertEqual(res['status_code'], 403)

    def test_blocks_access_to_foreign_resource(self):
        res = validate_tenant_access(
            request_tenant_id='org_acme',
            user_tenant_id='org_acme',
            resource_tenant_id='org_other',
        )
        self.assertFalse(res['allowed'])
        self.assertEqual(res['status_code'], 404)


if __name__ == '__main__':
    unittest.main()
