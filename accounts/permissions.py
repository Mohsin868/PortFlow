
from .models import User


# Central list of operational permissions.
# These are application-level permissions, separate from Django model permissions.

PORTFLOW_PERMISSIONS = {
    # Freight operations
    "freight.view_manifest",
    "freight.create_manifest",
    "freight.update_manifest",
    "freight.submit_manifest",
    "freight.record_arrival",
    "freight.start_processing",

    "freight.view_wagon",
    "freight.manage_wagon",
    "freight.view_container",
    "freight.manage_container",

    # Yard operations
    "yard.view_yard",
    "yard.manage_yard",
    "yard.assign_container",
    "yard.update_container_location",

    # Customs operations
    "customs.view_declaration",
    "customs.create_declaration",
    "customs.update_declaration",
    "customs.submit_declaration",
    "customs.inspect_container",
    "customs.record_inspection",
    "customs.review_inspection",
    "customs.manage_holds",
    "customs.clear_customs",

    # Financial operations
    "finance.view_invoice",
    "finance.create_invoice",
    "finance.calculate_duty",
    "finance.view_payment",
    "finance.record_payment",
    "finance.verify_payment",


    # Warehouse operations
    "warehouse.view_inventory",
    "warehouse.manage_inventory",
    "warehouse.receive_container",
    "warehouse.store_container",
    "warehouse.authorize_dispatch",


    # Security and release operations
    "security.view_clearance",
    "security.perform_security_check",
    "security.clear_container",
    "security.manage_holds",
    "gate.view_pass",
    "gate.issue_pass",
    "gate.release_container",

    # Reporting and user administration
    "reports.view",
    "users.view",
    "users.manage",
}


# Role-to-permission mapping.
# A role receives only the permissions explicitly listed here.

ROLE_PERMISSIONS = {
    User.Role.ADMINISTRATOR: PORTFLOW_PERMISSIONS,

    User.Role.FREIGHT_OPERATOR: {
        "freight.view_manifest",
        "freight.create_manifest",
        "freight.update_manifest",
        "freight.submit_manifest",
        "freight.record_arrival",
        "freight.start_processing",
        
        "yard.view_yard",
        
        "freight.view_wagon",
        "freight.manage_wagon",
        "freight.view_container",
        "freight.manage_container",
    },

    User.Role.IMPORTER: {
        "freight.view_manifest",
        "customs.view_declaration",
        "customs.create_declaration",
        "customs.update_declaration",
        "customs.submit_declaration",
        "finance.view_invoice",
        "gate.view_pass",
    },

    User.Role.CLEARING_AGENT: {
        "freight.view_manifest",
        "customs.view_declaration",
        "customs.create_declaration",
        "customs.update_declaration",
        "customs.submit_declaration",
        "finance.view_invoice",
        "finance.calculate_duty",
        "gate.view_pass",
    },

    User.Role.CUSTOMS_INSPECTOR: {
        "customs.view_declaration",
        "customs.inspect_container",
        "customs.record_inspection",
        "customs.manage_holds",
    },

    User.Role.CUSTOMS_SUPERVISOR: {
        "customs.view_declaration",
        "customs.review_inspection",
        "customs.manage_holds",
        "customs.clear_customs",
        "reports.view",
    },


    User.Role.WAREHOUSE_MANAGER: {
        "yard.view_yard",
        "warehouse.view_inventory",
        "warehouse.manage_inventory",
        "warehouse.receive_container",
        "warehouse.store_container",
        "warehouse.authorize_dispatch",
    },


    User.Role.FINANCIAL_OFFICER: {
        "finance.view_invoice",
        "finance.create_invoice",
        "finance.calculate_duty",
        "finance.view_payment",
        "finance.record_payment",
        "finance.verify_payment",
        "reports.view",
    },

    User.Role.SECURITY_OFFICER: {
        "security.view_clearance",
        "security.perform_security_check",
        "security.clear_container",
        "security.manage_holds",
        "gate.view_pass",
        "gate.issue_pass",
        "gate.release_container",
    },

    User.Role.YARD_OPERATOR: {
        "yard.view_yard",
        "yard.assign_container",
        "yard.update_container_location",
    },
}


def user_has_permission(user, permission):
    """
    Return whether an authenticated user has a specific
    PortFlow operational permission.
    """

    if not user or not user.is_authenticated:
        return False

    if not user.is_active:
        return False

    if permission not in PORTFLOW_PERMISSIONS:
        return False

    if user.is_superuser:
        return True

    role_permissions = ROLE_PERMISSIONS.get(user.role, set())

    return permission in role_permissions


def user_has_any_permission(user, permissions):
    """Return whether a user has at least one requested permission."""

    return any(
        user_has_permission(user, permission)
        for permission in permissions
    )


def user_has_all_permissions(user, permissions):
    """Return whether a user has every requested permission."""

    return all(
        user_has_permission(user, permission)
        for permission in permissions
    )
