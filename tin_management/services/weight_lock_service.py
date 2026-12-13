
import frappe
from frappe import _


def lock_weight_records(doc):
    """Lock referenced weight records in deterministic order."""

    record_names = sorted({
        row.custom_tin_weight_record
        for row in doc.get("items") or []
        if row.custom_tin_weight_record
    })

    locked_records = {}

    for record_name in record_names:

        records = frappe.db.sql(
            """
            SELECT *
            FROM `tabTin Weight Record`
            WHERE name = %s
            FOR UPDATE
            """,
            (record_name,),
            as_dict=True,
        )

        if not records:
            frappe.throw(
                _("Tin Weight Record {0} does not exist.")
                .format(record_name)
            )

        locked_records[record_name] = records[0]

    return locked_records