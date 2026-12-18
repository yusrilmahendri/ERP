
import frappe
from frappe import _


ALLOWED_ROLES = {
    "Tin Warehouse Staff",
    "Tin Warehouse Manager",
}


def execute(filters=None):
    filters = frappe._dict(filters or {})

    validate_access()
    validate_filters(filters)

    columns = get_columns()
    data = get_data(filters)

    return columns, data


def validate_access():
    user = frappe.session.user

    if user == "Administrator":
        return

    roles = set(frappe.get_roles(user))

    if not roles.intersection(ALLOWED_ROLES):
        frappe.throw(
            _("You are not permitted to access this report."),
            frappe.PermissionError
        )

    if not frappe.has_permission("Warehouse", "report"):
        frappe.throw(
            _("Warehouse report permission is required."),
            frappe.PermissionError
        )


def validate_filters(filters):
    if not filters.get("company"):
        frappe.throw(_("Company is required."))

    if not filters.get("warehouse"):
        frappe.throw(_("Warehouse is required."))

    company = frappe.get_doc(
        "Company", filters.company
    )

    company.check_permission("read")

    warehouse = frappe.get_doc(
        "Warehouse", filters.warehouse
    )

    warehouse.check_permission("read")

    if warehouse.company != company.name:
        frappe.throw(
            _("Warehouse does not belong to the selected company.")
        )

    if warehouse.is_group:
        frappe.throw(
            _("Please select a non-group warehouse.")
        )

    if filters.get("item_code"):
        item = frappe.get_doc(
            "Item", filters.item_code
        )

        item.check_permission("read")

        if not item.is_stock_item:
            frappe.throw(
                _("Please select a stock item.")
            )


def get_columns():
    return [
        {
            "label": _("Item Code"),
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 160,
        },
        {
            "label": _("Item Name"),
            "fieldname": "item_name",
            "fieldtype": "Data",
            "width": 220,
        },
        {
            "label": _("Warehouse"),
            "fieldname": "warehouse",
            "fieldtype": "Link",
            "options": "Warehouse",
            "width": 220,
        },
        {
            "label": _("Stock UOM"),
            "fieldname": "stock_uom",
            "fieldtype": "Link",
            "options": "UOM",
            "width": 120,
        },
        {
            "label": _("Actual Quantity"),
            "fieldname": "actual_qty",
            "fieldtype": "Float",
            "width": 160,
        },
    ]


def get_data(filters):
    bin_filters = {
        "warehouse": filters.warehouse
    }

    if filters.get("item_code"):
        bin_filters["item_code"] = filters.item_code

    bins = frappe.get_all(
        "Bin",
        filters=bin_filters,
        fields=[
            "item_code",
            "warehouse",
            "actual_qty",
        ],
        order_by="item_code asc"
    )

    data = []

    for row in bins:
        item = frappe.get_doc(
            "Item", row.item_code
        )

        if not frappe.has_permission(
            "Item",
            ptype="read",
            doc=item
        ):
            continue

        data.append({
            "item_code": row.item_code,
            "item_name": item.item_name,
            "warehouse": row.warehouse,
            "stock_uom": item.stock_uom,
            "actual_qty": row.actual_qty,
        })

    return data
