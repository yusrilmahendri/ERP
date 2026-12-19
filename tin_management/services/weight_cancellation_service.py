
import frappe
from frappe import _

from tin_management.services.weight_reference_service import (
    find_existing_reference,
)


def validate_weight_cancellation(doc):
    # Acquire the same row lock used by stock transactions.
    records = frappe.db.sql(
        """
        SELECT name
        FROM `tabTin Weight Record`
        WHERE name = %s
        FOR UPDATE
        """,
        (doc.name,),
        as_dict=True,
    )

    if not records:
        frappe.throw(
            _("Tin Weight Record does not exist.")
        )

    # Check current references after obtaining the lock.
    existing = find_existing_reference(
        record_name=doc.name,
        for_update=True,
    )

    if existing:
        frappe.throw(
            _(
                "Tin Weight Record {0} cannot be cancelled "
                "because it is used in an active transaction."
            ).format(doc.name)
        )
