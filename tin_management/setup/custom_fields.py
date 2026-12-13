from frappe.custom.doctype.custom_field.custom_field import (create_custom_fields)
from tin_management.setup.database_indexes import (
    setup_database_indexes,
)

def get_weight_fields():
    return [
        {
            "fieldname": "custom_tin_weight_section",
            "label": "Tin Weight Measurement",
            "fieldtype": "Section Break",
            "insert_after": "weight_uom",
            "search_index": 1,
            "no_copy": 1,
        },
        {
            "fieldname": "custom_tin_weight_record",
            "label": "Tin Weight Record",
            "fieldtype": "Link",
            "options": "Tin Weight Record",
            "insert_after": "custom_tin_weight_section",
            "no_copy": 1,
        },
        {
            "fieldname": "custom_gross_weight",
            "label": "Gross Weight",
            "fieldtype": "Float",
            "precision": "3",
            "read_only": 1,
            "non_negative": 1,
            "no_copy": 1,
            "insert_after": "custom_tin_weight_record",
        },
        {
            "fieldname": "custom_tare_weight",
            "label": "Tare Weight",
            "fieldtype": "Float",
            "precision": "3",
            "read_only": 1,
            "non_negative": 1,
            "no_copy": 1,
            "insert_after": "custom_gross_weight",
        },
        {
            "fieldname": "custom_net_weight",
            "label": "Net Weight",
            "fieldtype": "Float",
            "precision": "3",
            "read_only": 1,
            "non_negative": 1,
            "no_copy": 1,
            "insert_after": "custom_tare_weight",
        },
        {
            "fieldname": "custom_weight_uom",
            "label": "Actual Weight UOM",
            "fieldtype": "Link",
            "options": "UOM",
            "read_only": 1,
            "no_copy": 1,
            "insert_after": "custom_net_weight",
        },
    ]


def setup_custom_fields():
    custom_fields = {
        "Purchase Receipt Item": get_weight_fields(),
        "Delivery Note Item": get_weight_fields(),
    }

    create_custom_fields(
        custom_fields,
        update=True
    )

    setup_database_indexes()

    print("Tin Weight Custom Fields setup completed.")