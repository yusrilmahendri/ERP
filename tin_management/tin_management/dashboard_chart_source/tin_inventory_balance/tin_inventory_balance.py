
import frappe

from frappe import _
from frappe.utils import add_days, flt, getdate, nowdate
from frappe.utils.dateutils import get_from_date_from_timespan
from tin_management.tin_management.report.tin_stock_quantity_report.tin_stock_quantity_report import (
    validate_access,
)

WEIGHT_PRECISION = 3
MAX_RANGE_DAYS = 366
SUPPORTED_UOM = "Kg"
STOCK_SCOPE = {
    "company": "PT Timah Tbk",
    "warehouse": "Gudang Timah - PTT",
    "item_code": "TIN-001",
}

@frappe.whitelist()
def get(
    chart_name=None,
    chart=None,
    no_cache=None,
    filters=None,
    from_date=None,
    to_date=None,
    timespan=None,
    time_interval=None,
    heatmap_year=None,
    refresh=None,
):
    """Return daily closing inventory balances."""

    chart = resolve_chart(chart_name, chart)

    filters = frappe.parse_json(
        filters or chart.get("filters_json") or "{}"
    )

    filters = validate_filters(filters)

    from_date, to_date = resolve_date_range(
        chart,
        from_date,
        to_date,
        timespan,
        time_interval,
    )

    opening_balance = get_opening_balance(
        filters,
        from_date,
    )

    entries = get_stock_entries(
        filters,
        from_date,
        to_date,
    )

    return build_daily_balance(
        from_date,
        to_date,
        opening_balance,
        entries,
    )


def resolve_chart(chart_name, chart):
    """Resolve dashboard configuration."""

    if chart_name:
        doc = frappe.get_doc(
            "Dashboard Chart",
            chart_name,
        )

        doc.check_permission("read")

        return doc

    return frappe._dict(
        frappe.parse_json(chart) or {}
    )


def resolve_date_range(
    chart,
    from_date=None,
    to_date=None,
    timespan=None,
    time_interval=None,
):
    """Resolve and validate the requested date range."""

    timespan = (
        timespan
        or chart.get("timespan")
        or "Last Month"
    )

    time_interval = (
        time_interval
        or chart.get("time_interval")
        or "Daily"
    )

    if time_interval != "Daily":
        frappe.throw(
            _("Only Daily time interval is supported.")
        )

    if timespan == "Select Date Range":
        from_date = from_date or chart.get("from_date")
        to_date = to_date or chart.get("to_date")

        if not from_date or not to_date:
            frappe.throw(
                _("From Date and To Date are required.")
            )

    to_date = getdate(to_date or nowdate())

    if not from_date:
        from_date = get_from_date_from_timespan(
            to_date,
            timespan,
        )

    from_date = getdate(from_date)

    if from_date > to_date:
        frappe.throw(
            _("From Date cannot be after To Date.")
        )

    if (to_date - from_date).days + 1 > MAX_RANGE_DAYS:
        frappe.throw(
            _("Date range cannot exceed 366 days.")
        )

    return from_date, to_date


def validate_filters(filters):
    """Validate filter values and document permissions."""

    validate_access()

    if not isinstance(filters, dict):
        frappe.throw(_("Invalid chart filters."))

    required_fields = {
        "company": "Company",
        "item_code": "Item",
        "warehouse": "Warehouse",
    }

    validated = frappe._dict()

    for fieldname, doctype in required_fields.items():

        value = filters.get(fieldname)

        if not isinstance(value, str) or not value.strip():
            frappe.throw(
                _("{0} is required.").format(doctype)
            )

        doc = frappe.get_doc(doctype, value)

        frappe.has_permission(
            doctype=doctype,
            doc=doc,
            ptype="read",
            throw=True,
            ignore_share_permissions=True,
        )

        validated[fieldname] = value

    # Validate permitted stock scope.
    for fieldname, expected in STOCK_SCOPE.items():
        if validated.get(fieldname) != expected:
            frappe.throw(
                _("Selected stock scope is not permitted."),
                frappe.PermissionError,
            )

    warehouse = frappe.get_doc(
        "Warehouse",
        validated.warehouse,
    )

    if warehouse.company != validated.company:
        frappe.throw(
            _("Warehouse does not belong to selected Company.")
        )

    if warehouse.is_group:
        frappe.throw(
            _("Please select a non-group Warehouse.")
        )

    item = frappe.get_doc(
        "Item",
        validated.item_code,
    )

    if not item.is_stock_item:
        frappe.throw(
            _("Selected Item must be a stock item.")
        )

    if item.stock_uom != SUPPORTED_UOM:
        frappe.throw(
            _("Only Kg stock UOM is currently supported.")
        )

    return validated

def get_base_filters(filters):
    """Return common Stock Ledger filters."""

    return {
        "company": filters.company,
        "item_code": filters.item_code,
        "warehouse": filters.warehouse,
        "is_cancelled": 0,
        "docstatus": ["<", 2],
    }


def get_opening_balance(filters, from_date):
    """Get the last available balance before the start date."""

    ledger_filters = get_base_filters(filters)

    ledger_filters["posting_date"] = [
        "<",
        from_date,
    ]

    entries = frappe.get_all(
        "Stock Ledger Entry",
        fields=["qty_after_transaction"],
        filters=ledger_filters,
        order_by=(
            "posting_datetime desc, "
            "creation desc, name desc"
        ),
        limit_page_length=1,
    )

    if not entries:
        return 0.0

    return flt(
        entries[0].qty_after_transaction,
        WEIGHT_PRECISION,
    )


def get_stock_entries(filters, from_date, to_date):
    """Get stock ledger entries within the requested period."""

    ledger_filters = get_base_filters(filters)

    ledger_filters["posting_date"] = [
        "between",
        [from_date, to_date],
    ]

    return frappe.get_all(
        "Stock Ledger Entry",
        fields=[
            "posting_date",
            "posting_datetime",
            "qty_after_transaction",
        ],
        filters=ledger_filters,
        order_by=(
            "posting_datetime asc, "
            "creation asc, name asc"
        ),
        limit_page_length=0,
    )


def build_daily_balance(
    from_date,
    to_date,
    opening_balance,
    entries,
):
    """Build daily closing balances with carry-forward."""

    daily_balances = {}

    for entry in entries:
        posting_date = getdate(entry.posting_date)

        daily_balances[posting_date] = flt(
            entry.qty_after_transaction,
            WEIGHT_PRECISION,
        )

    labels = []
    values = []

    current_date = getdate(from_date)
    balance = flt(
        opening_balance,
        WEIGHT_PRECISION,
    )

    while current_date <= getdate(to_date):

        if current_date in daily_balances:
            balance = daily_balances[current_date]

        labels.append(
            current_date.strftime("%d %b %Y")
        )

        values.append(balance)

        current_date = getdate(
            add_days(current_date, 1)
        )

    return {
        "labels": labels,
        "datasets": [
            {
                "name": _("Closing Stock (Kg)"),
                "values": values,
            }
        ],
        "type": "line",
    }