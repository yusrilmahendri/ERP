
from tin_management.services.weight_lock_service import (
    lock_weight_records,
)

from tin_management.services.weight_validation_service import (
    validate_weight_record,
    synchronize_weight_fields,
    clear_weight_fields,
)

from tin_management.services.weight_reference_service import (
    validate_duplicate_rows,
    validate_external_reference,
)

from tin_management.services.weight_quantity_service import (
    validate_weight_quantity,
)

def validate_weight_records(doc, method=None):
    # Step 1: Prevent duplicate rows
    validate_duplicate_rows(doc)

    # Step 2: Acquire database locks
    locked_records = lock_weight_records(doc)

    # Step 3: Validate transaction items
    for row in doc.get("items") or []:
        record_name = row.custom_tin_weight_record

        if not record_name:
            clear_weight_fields(row)
            continue

        # Step 4: Validate current weight data
        record = validate_weight_record(
            record_name=record_name,
            company=doc.company,
            item_code=row.item_code,
            row_index=row.idx,
            locked_record=locked_records[record_name],
        )

        # Step 5: Validate current references
        validate_external_reference(
            doc,
            row,
            for_update=True,
        )

        # Step 6: quantity & UOM validation
        validate_weight_quantity(doc, row, record)

        # Step 7: Synchronize weight fields
        synchronize_weight_fields(
            row,
            record,
        )
