
import frappe
from frappe import _
from frappe.utils import flt

from tin_management.tin_management.report.tin_stock_quantity_report.tin_stock_quantity_report import execute


@frappe.whitelist()
def get_current_stock(filters=None):

    stock_filters = {
        "company": "PT Timah Tbk",
        "warehouse": "Gudang Timah - PTT",
        "item_code": "TIN-001",
    }

    _, data = execute(stock_filters)

    if any(row["stock_uom"] != "Kg" for row in data):
        frappe.throw(
            _("Stock UOM must be Kg.")
        )

    total_stock = sum(
        flt(row["actual_qty"])
        for row in data
    )

    return {
        "value": total_stock,
        "fieldtype": "Float",
        "route": [
            "query-report",
            "Tin Stock Quantity Report"
        ],
        "route_options": stock_filters
    }
