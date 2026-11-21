"""
Multi-Tenant Workspace Isolation Guard
Validates tenant_id consistency across requests and database queries,
preventing cross-tenant data leaks and unauthorized cross-organization access.
"""

from typing import Dict, Any, Optional


def validate_tenant_access(
  request_tenant_id: Optional[str],
  user_tenant_id: Optional[str],
  resource_tenant_id: Optional[str],
) -> Dict[str, Any]:
  if not request_tenant_id or not request_tenant_id.strip():
    return {'allowed': False, 'status_code': 400, 'reason': 'Missing X-Tenant-ID header'}

  req_tenant = request_tenant_id.strip().lower()

  # Ensure user belongs to the requested tenant
  if user_tenant_id and user_tenant_id.strip().lower() != req_tenant:
    return {
      'allowed': False,
      'status_code': 403,
      'reason': f"User tenant '{user_tenant_id}' forbidden from accessing tenant '{req_tenant}'",
    }

  # Ensure target resource belongs to the requested tenant
  if resource_tenant_id and resource_tenant_id.strip().lower() != req_tenant:
    return {
      'allowed': False,
      'status_code': 404,
      'reason': 'Resource does not exist in this tenant scope',
    }

  return {'allowed': True, 'tenant_id': req_tenant, 'status_code': 200}
