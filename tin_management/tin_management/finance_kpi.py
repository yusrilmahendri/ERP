import frappe

from frappe.utils import flt, getdate, nowdate

from tin_management.tin_management.dashboard_chart_source.daily_gross_profit_trend.daily_gross_profit_trend import (
    get as get_gross_profit_trend,
    validate_permission,
)


def get_finance_summary():
    validate_permission()

    # Month to Date
    to_date = getdate(nowdate())
    from_date = to_date.replace(day=1)

    result = get_gross_profit_trend(
        from_date=from_date,
        to_date=to_date,
        time_interval="Daily",
    )

    datasets = result["datasets"]

    revenue = flt(
        sum(datasets[0]["values"]),
        2,
    )

    cogs = flt(
        sum(datasets[1]["values"]),
        2,
    )

    gross_profit = flt(
        revenue - cogs,
        2,
    )

    gross_profit_margin = (
        flt((gross_profit / revenue) * 100, 2)
        if revenue
        else 0
    )

    return {
        "revenue": revenue,
        "cogs": cogs,
        "gross_profit": gross_profit,
        "gross_profit_margin": gross_profit_margin,
    }


@frappe.whitelist()
def get_sales_revenue(filters=None):
    summary = get_finance_summary()

    return {
        "value": summary["revenue"],
        "fieldtype": "Currency",
        "options": "IDR",
    }


@frappe.whitelist()
def get_total_cogs(filters=None):
    summary = get_finance_summary()

    return {
        "value": summary["cogs"],
        "fieldtype": "Currency",
        "options": "IDR",
    }


@frappe.whitelist()
def get_gross_profit(filters=None):
    summary = get_finance_summary()

    return {
        "value": summary["gross_profit"],
        "fieldtype": "Currency",
        "options": "IDR",
    }


@frappe.whitelist()
def get_gross_profit_margin(filters=None):
    summary = get_finance_summary()

    return {
        "value": summary["gross_profit_margin"],
        "fieldtype": "Percent",
    }