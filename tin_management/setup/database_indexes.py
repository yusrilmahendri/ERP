
import frappe


REFERENCE_DOCTYPES = [
    "Purchase Receipt Item",
    "Delivery Note Item",
]

REFERENCE_FIELD = "custom_tin_weight_record"
INDEX_NAME = "idx_tin_weight_record"


def setup_database_indexes():
    for doctype in REFERENCE_DOCTYPES:
        indexes = frappe.db.sql(
            f"""
            SHOW INDEX FROM `tab{doctype}`
            WHERE Column_name = %s
            AND Seq_in_index = 1
            """,
            (REFERENCE_FIELD,),
            as_dict=True,
        )

        if indexes:
            print(f"SKIP: Index already exists on {doctype}")
            continue

        frappe.db.add_index(
            doctype,
            [REFERENCE_FIELD],
            index_name=INDEX_NAME,
        )

        print(f"PASS: Index created on {doctype}")
