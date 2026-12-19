
import frappe

from frappe.tests import UnitTestCase

from tin_management.services.weight_service import (
    calculate_net_weight,
)


class TestWeightService(UnitTestCase):

    def test_calculate_normal_weight(self):
        result = calculate_net_weight(1600, 100)

        self.assertEqual(result, 1500.0)

    def test_calculate_zero_tare(self):
        result = calculate_net_weight(1000, 0)

        self.assertEqual(result, 1000.0)

    def test_calculate_decimal_weight(self):
        result = calculate_net_weight(100.5, 10.2)

        self.assertAlmostEqual(result, 90.3, places=3)

    def test_tare_exceeds_gross(self):
        with self.assertRaises(frappe.ValidationError):
            calculate_net_weight(100, 150)

    def test_negative_gross_weight(self):
        with self.assertRaises(frappe.ValidationError):
            calculate_net_weight(-100, 10)

    def test_negative_tare_weight(self):
        with self.assertRaises(frappe.ValidationError):
            calculate_net_weight(100, -10)

    def test_equal_gross_and_tare(self):
        result = calculate_net_weight(100, 100)

        self.assertEqual(result, 0.0)

    def test_zero_weight(self):
        result = calculate_net_weight(0, 0)

        self.assertEqual(result, 0.0)

    def test_three_decimal_precision(self):
        result = calculate_net_weight(10.123, 1.111)

        self.assertAlmostEqual(result, 9.012, places=3)

    def test_round_net_weight_up(self):
        result = calculate_net_weight(
            100.1239,
            10.1111,
        )

        self.assertEqual(result, 90.013)

    def test_round_net_weight_down(self):
        result = calculate_net_weight(
            100.1231,
            10.1110,
        )

        self.assertEqual(result, 90.012)

    def test_small_positive_weight(self):
        result = calculate_net_weight(
            1.0009,
            1.0,
        )

        self.assertEqual(result, 0.001)

    def test_weight_below_precision(self):
        result = calculate_net_weight(
            1.0001,
            1.0,
        )

        self.assertEqual(result, 0.0)

    def test_large_weight(self):
        result = calculate_net_weight(
            1000000.1239,
            100.1111,
        )

        self.assertEqual(result, 999900.013)
