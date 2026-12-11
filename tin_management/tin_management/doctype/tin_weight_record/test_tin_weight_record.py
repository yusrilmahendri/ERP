
# Copyright (c) 2026, Yusril Mahendri and contributors
# For license information, please see license.txt

import frappe

from frappe.tests import IntegrationTestCase
from frappe.utils import today


IGNORE_TEST_RECORD_DEPENDENCIES = [
    "Company",
    "Item",
    "UOM",
]


class TestTinWeightRecord(IntegrationTestCase):

    def create_weight_record(self, gross=1500, tare=100):
        doc = frappe.get_doc({
            "doctype": "Tin Weight Record",
            "weighing_date": today(),
            "company": "PT Timah Tbk",
            "item_code": "TIN-001",
            "gross_weight": gross,
            "tare_weight": tare,
            "weight_uom": "Kg",
            "remarks": "Automated integration testing"
        })

        return doc.insert()

    def test_create_document(self):
        doc = self.create_weight_record()

        self.assertTrue(
            frappe.db.exists("Tin Weight Record", doc.name)
        )

        self.assertEqual(doc.net_weight, 1400.0)
        self.assertEqual(doc.docstatus, 0)

    def test_read_document(self):
        doc = self.create_weight_record()

        saved_doc = frappe.get_doc(
            "Tin Weight Record", doc.name
        )

        self.assertEqual(saved_doc.gross_weight, 1500.0)
        self.assertEqual(saved_doc.tare_weight, 100.0)
        self.assertEqual(saved_doc.net_weight, 1400.0)

    def test_update_document(self):
        doc = self.create_weight_record()

        doc.gross_weight = 2000
        doc.tare_weight = 200
        doc.save()
        doc.reload()

        self.assertEqual(doc.net_weight, 1800.0)

    def test_invalid_weight(self):
        with self.assertRaises(frappe.ValidationError):
            self.create_weight_record(
                gross=100,
                tare=150
            )

    def test_delete_document(self):
        doc = self.create_weight_record()
        name = doc.name

        frappe.delete_doc(
            "Tin Weight Record",
            name
        )

        self.assertFalse(
            frappe.db.exists("Tin Weight Record", name)
        )

    def test_submit_document(self):
        doc = self.create_weight_record()

        doc.submit()
        doc.reload()

        self.assertEqual(doc.docstatus, 1)
        self.assertEqual(doc.net_weight, 1400.0)

    def test_submitted_document_protection(self):
        doc = self.create_weight_record()

        doc.submit()
        doc.gross_weight = 2000

        with self.assertRaises(frappe.ValidationError):
            doc.save()

        doc.reload()

        self.assertEqual(doc.gross_weight, 1500.0)
        self.assertEqual(doc.net_weight, 1400.0)
        self.assertEqual(doc.docstatus, 1)

    def test_cancel_and_amend(self):
        original = self.create_weight_record()

        original.submit()
        original.cancel()

        self.assertEqual(original.docstatus, 2)

       # Create a new amendment document
        amended = frappe.copy_doc(original)

        # Reset document status to Draft
        amended.docstatus = 0

        amended.amended_from = original.name
        amended.gross_weight = 1600

        amended.insert()

        self.assertEqual(amended.docstatus, 0)
        self.assertEqual(amended.net_weight, 1500.0)
        self.assertEqual(
            amended.amended_from,
            original.name
        )

        amended.submit()
        amended.reload()
        original.reload()

        self.assertEqual(amended.docstatus, 1)
        self.assertEqual(original.docstatus, 2)
        self.assertEqual(original.net_weight, 1400.0)
        self.assertEqual(amended.net_weight, 1500.0)
