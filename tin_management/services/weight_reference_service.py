
import frappe
from frappe import _


TRANSACTION_DOCTYPES = {
    "Purchase Receipt": "Purchase Receipt Item",
    "Delivery Note": "Delivery Note Item",
}


def validate_duplicate_rows(doc):
    used_records = set()

    for row in doc.get("items") or []:
        record_name = row.custom_tin_weight_record

        if not record_name:
            continue

        if record_name in used_records:
            frappe.throw(
                _(
                    "Row {0}: Tin Weight Record {1} "
                    "is duplicated in this transaction."
                ).format(row.idx, record_name)
            )

        used_records.add(record_name)


def find_existing_reference(
    record_name,
    current_doctype=None,
    current_name=None,
    for_update=False,
):
    for parent_doctype, child_doctype in (
        TRANSACTION_DOCTYPES.items()
    ):
        conditions = [
            "custom_tin_weight_record = %s",
            "parenttype = %s",
            "parentfield = %s",
            "docstatus IN (0, 1)",
        ]

        values = [
            record_name,
            parent_doctype,
            "items",
        ]

        if (
            parent_doctype == current_doctype
            and current_name
        ):
            conditions.append("parent != %s")
            values.append(current_name)

        where_clause = " AND ".join(conditions)

        lock_clause = (
            "FOR UPDATE" if for_update else ""
        )

        existing = frappe.db.sql(
            f"""
            SELECT
                parent,
                idx,
                docstatus
            FROM `tab{child_doctype}`
            WHERE {where_clause}
            LIMIT 1
            {lock_clause}
            """,
            tuple(values),
            as_dict=True,
        )

        if existing:
            return frappe._dict({
                "doctype": parent_doctype,
                "name": existing[0].parent,
                "row_index": existing[0].idx,
                "docstatus": existing[0].docstatus,
            })

    return None


def validate_external_reference(
    doc,
    row,
    for_update=False,
):
    record_name = row.custom_tin_weight_record

    if not record_name:
        return

    existing = find_existing_reference(
        record_name=record_name,
        current_doctype=doc.doctype,
        current_name=doc.name,
        for_update=for_update,
    )

    if existing:
        frappe.throw(
            _(
                "Row {0}: Tin Weight Record {1} "
                "is already used in another active transaction."
            ).format(
                row.idx,
                record_name,
            )
        )
