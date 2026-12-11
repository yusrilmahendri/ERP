
# Copyright (c) 2026, Yusril Mahendri and contributors
# For license information, please see license.txt

from frappe.model.document import Document

from tin_management.services.weight_service import (
    calculate_net_weight,
    validate_weight,
)


class TinWeightRecord(Document):

    def validate(self):
        self.calculate_net_weight()

    def validate_weight(self):
        validate_weight(
            self.gross_weight,
            self.tare_weight
        )

    def calculate_net_weight(self):
        self.net_weight = calculate_net_weight(
            self.gross_weight,
            self.tare_weight
        )
