
import frappe
from frappe import _
from frappe.utils import flt

from tin_management.services.weight_service import (
    calculate_net_weight,
)


def check_weight_read_permission(doc):
    """Require read permission without document sharing."""

    frappe.has_permission(
        doctype="Tin Weight Record",
        ptype="read",
        doc=doc,
        user=frappe.session.user,
        throw=True,
        ignore_share_permissions=True,
    )


def validate_weight_record(
    record_name,
    company,
    item_code,
    row_index,
    locked_record=None,
):
    if locked_record is None:
        if not frappe.db.exists(
            "Tin Weight Record",
            record_name,
        ):
            frappe.throw(
                _("Row {0}: Tin Weight Record does not exist.")
                .format(row_index)
            )

        record = frappe.get_doc(
            "Tin Weight Record",
            record_name,
        )

        check_weight_read_permission(record)

    else:
        if locked_record.name != record_name:
            frappe.throw(
                _("Row {0}: Invalid locked weight record.")
                .format(row_index)
            )

        # Build permission-check document from locked data.
        permission_doc = frappe.get_doc({
            "doctype": "Tin Weight Record",
            **locked_record,
        })

        check_weight_read_permission(permission_doc)

        record = locked_record

    if record.docstatus != 1:
        frappe.throw(
            _("Row {0}: Tin Weight Record must be submitted.")
            .format(row_index)
        )

    if record.company != company:
        frappe.throw(
            _("Row {0}: Weight Record company does not match.")
            .format(row_index)
        )

    if record.item_code != item_code:
        frappe.throw(
            _("Row {0}: Weight Record item does not match.")
            .format(row_index)
        )

    if not record.weight_uom:
        frappe.throw(
            _("Row {0}: Weight UOM is required.")
            .format(row_index)
        )

    if (
        record.gross_weight is None
        or record.tare_weight is None
    ):
        frappe.throw(
            _("Row {0}: Gross and Tare Weight are required.")
            .format(row_index)
        )

    expected_net_weight = calculate_net_weight(
        record.gross_weight,
        record.tare_weight,
    )

    if (
        record.net_weight is None
        or flt(record.net_weight, 3)
        != flt(expected_net_weight, 3)
    ):
        frappe.throw(
            _("Row {0}: Net Weight is inconsistent.")
            .format(row_index)
        )

    return record


def synchronize_weight_fields(row, record):
    row.custom_gross_weight = record.gross_weight
    row.custom_tare_weight = record.tare_weight
    row.custom_net_weight = record.net_weight
    row.custom_weight_uom = record.weight_uom


def clear_weight_fields(row):
    row.custom_gross_weight = 0
    row.custom_tare_weight = 0
    row.custom_net_weight = 0
    row.custom_weight_uom = None
