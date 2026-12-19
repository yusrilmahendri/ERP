import frappe


TIN_ROLES = (
    "Tin Weighing Operator",
    "Tin Weighing Supervisor",
    "Tin Warehouse Staff",
    "Tin Warehouse Manager",
    "Tin Purchase Staff",
    "Tin Purchase Manager",
    "Tin Sales Staff",
    "Tin Sales Manager",
    "Tin Finance Staff",
    "Tin Finance Manager",
)


def setup_roles():
    """Create roles required by Tin Management."""

    for role_name in TIN_ROLES:

        if frappe.db.exists("Role", role_name):
            print(f"SKIP: Role already exists: {role_name}")
            continue

        role = frappe.get_doc({
            "doctype": "Role",
            "role_name": role_name,
            "desk_access": 1,
            "disabled": 0,
            "is_custom": 1,
        })

        role.insert()

        print(f"PASS: Role created: {role_name}")