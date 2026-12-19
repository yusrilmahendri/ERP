
import frappe

from frappe import _
from frappe.utils import add_days, flt, getdate, nowdate
from frappe.utils.dateutils import (
    get_from_date_from_timespan,
    get_period_ending,
)
from erpnext.accounts.report.gross_profit.gross_profit import (
    execute as execute_gross_profit_report,
)


COMPANY = "PT Timah Tbk"

ALLOWED_ROLES = {
    "Tin Finance Manager",
    "Tin Finance Staff",
}


def validate_permission():
    user = frappe.session.user

    if user == "Administrator":
        return

    roles = set(frappe.get_roles(user))

    if not roles.intersection(ALLOWED_ROLES):
        frappe.throw(
            _("You are not permitted to access Gross Profit Trend."),
            frappe.PermissionError,
        )

    if not frappe.has_permission(
        "Sales Invoice",
        ptype="read",
    ):
        frappe.throw(
            _("You are not permitted to access Sales Invoice."),
            frappe.PermissionError,
        )

    if not frappe.has_permission(
        "Company",
        ptype="read",
        doc=COMPANY,
    ):
        frappe.throw(
            _("You are not permitted to access this company."),
            frappe.PermissionError,
        )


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
):
    # 1. Validate RBAC
    validate_permission()

    # 2. Dashboard configuration
    if chart_name:
        chart = frappe.get_doc(
            "Dashboard Chart",
            chart_name,
        )
        chart.check_permission("read")
    else:
        chart = frappe._dict(
            frappe.parse_json(chart) or {}
        )

    # 3. Date configuration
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

    if timespan == "Select Date Range":
        from_date = from_date or chart.get("from_date")
        to_date = to_date or chart.get("to_date")

        if not from_date or not to_date:
            frappe.throw(
                _("Please select a date range.")
            )

    to_date = getdate(to_date or nowdate())

    from_date = getdate(
        from_date
        or get_from_date_from_timespan(
            to_date,
            timespan,
        )
    )

    if from_date > to_date:
        frappe.throw(_("Invalid date range."))

    if (to_date - from_date).days > 3660:
        frappe.throw(
            _("Please select a date range of up to 10 years.")
        )

    # 4. Validate time interval
    allowed_intervals = {
        "Daily",
        "Weekly",
        "Monthly",
        "Quarterly",
        "Yearly",
    }

    if time_interval not in allowed_intervals:
        frappe.throw(
            _("Unsupported time interval.")
        )

    # 5. Fetch data from ERPNext Gross Profit Report
    report_filters = frappe._dict({
        "company": COMPANY,
        "from_date": from_date,
        "to_date": to_date,
        "group_by": "Invoice",
        "include_returned_invoices": 1,
    })

    report_result = execute_gross_profit_report(
        report_filters
    )

    report_rows = report_result[1] or []

    records = []

    # 6. Extract invoice-level data
    for row in report_rows:

        # Skip item-level and total rows
        if row.get("indent") != 0:
            continue

        if not row.get("posting_date"):
            continue

        # Validate report structure
        required_fields = {
            "selling_amount",
            "buying_amount",
            "gross_profit",
        }

        if not required_fields.issubset(row.keys()):
            frappe.throw(
                _("Unexpected Gross Profit Report structure.")
            )

        posting_date = getdate(
            row.get("posting_date")
        )

        if not from_date <= posting_date <= to_date:
            continue

        records.append(
            frappe._dict({
                "posting_date": posting_date,
                "revenue": flt(
                    row.get("selling_amount")
                ),
                "cogs": flt(
                    row.get("buying_amount")
                ),
            })
        )

    # 7. Initialize chart periods
    periods = {}

    current_date = from_date

    while current_date <= to_date:

        period = get_period_ending(
            current_date,
            time_interval,
        )

        periods.setdefault(
            period,
            {
                "revenue": 0.0,
                "cogs": 0.0,
            },
        )

        current_date = getdate(
            add_days(current_date, 1)
        )

    # 8. Aggregate by selected interval
    for row in records:

        period = get_period_ending(
            row.posting_date,
            time_interval,
        )

        periods[period]["revenue"] += flt(
            row.revenue
        )

        periods[period]["cogs"] += flt(
            row.cogs
        )

    # 9. Prepare chart datasets
    labels = []
    revenue_values = []
    cogs_values = []
    gross_profit_values = []

    for date, value in sorted(periods.items()):

        revenue = value["revenue"]
        cogs = value["cogs"]

        gross_profit = revenue - cogs

        labels.append(
            date.strftime("%d-%m-%Y")
        )

        revenue_values.append(
            flt(revenue, 2)
        )

        cogs_values.append(
            flt(cogs, 2)
        )

        gross_profit_values.append(
            flt(gross_profit, 2)
        )

    # 10. Return chart response
    return {
        "labels": labels,
        "datasets": [
            {
                "name": _("Sales Revenue"),
                "values": revenue_values,
            },
            {
                "name": _("COGS"),
                "values": cogs_values,
            },
            {
                "name": _("Gross Profit"),
                "values": gross_profit_values,
            },
        ],
    }
