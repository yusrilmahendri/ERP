
import frappe
from frappe import _
from frappe.utils import flt


WEIGHT_PRECISION = 3
SUPPORTED_UOM = "Kg"


def validate_weight_quantity(doc, row, record):
    """Validate actual weight against ERPNext stock quantity."""

    if doc.get("is_return"):
        frappe.throw(
            _(
                "Row {0}: Tin Weight Record is not supported "
                "for return transactions."
            ).format(row.idx)
        )

    net_weight = flt(
        record.net_weight,
        WEIGHT_PRECISION,
    )

    if net_weight <= 0:
        frappe.throw(
            _("Row {0}: Net Weight must be greater than zero.")
            .format(row.idx)
        )

    if record.weight_uom != row.stock_uom:
        frappe.throw(
            _(
                "Row {0}: Weight UOM {1} must match "
                "Stock UOM {2}."
            ).format(
                row.idx,
                record.weight_uom,
                row.stock_uom,
            )
        )

    if (
        row.uom != SUPPORTED_UOM
        or row.stock_uom != SUPPORTED_UOM
    ):
        frappe.throw(
            _(
                "Row {0}: Only Kg is currently supported "
                "for Tin Weight transactions."
            ).format(row.idx)
        )

    if flt(row.conversion_factor) != 1:
        frappe.throw(
            _(
                "Row {0}: Conversion Factor must be 1 "
                "for Kg transactions."
            ).format(row.idx)
        )

    if doc.doctype == "Purchase Receipt":
        quantity = row.get("received_stock_qty")

        quantity_label = "Received Stock Quantity"

    elif doc.doctype == "Delivery Note":
        quantity = row.get("stock_qty")

        quantity_label = "Stock Quantity"

    else:
        frappe.throw(
            _("Unsupported stock transaction: {0}")
            .format(doc.doctype)
        )

    if quantity is None:
        frappe.throw(
            _("Row {0}: {1} has not been calculated.")
            .format(row.idx, _(quantity_label))
        )

    quantity = flt(quantity, WEIGHT_PRECISION)

    if quantity <= 0:
        frappe.throw(
            _("Row {0}: {1} must be greater than zero.")
            .format(row.idx, _(quantity_label))
        )

    if net_weight != quantity:
        frappe.throw(
            _(
                "Row {0}: Net Weight {1} {2} does not "
                "match {3} {4} {2}."
            ).format(
                row.idx,
                net_weight,
                row.stock_uom,
                _(quantity_label),
                quantity,
            )
        )
