import frappe
from frappe import _
from frappe.utils import flt

def validate_weight(gross_weight, tare_weight):
    gross = flt(gross_weight)
    tare = flt(tare_weight)
    
    if gross < 0:
        frappe.throw(_("Gross Weight cannot be negative."))
    
    if tare < 0:
        frappe.throw(_("Tare Weight cannot be negative."))
    
    if tare > gross:
        frappe.throw(_("Tare Weight cannot exceed Gross Weight."))
        
def calculate_net_weight(gross_weight, tare_weight):
    validate_weight(gross_weight, tare_weight)
    gross = flt(gross_weight)
    tare = flt(tare_weight)
    return gross - tare