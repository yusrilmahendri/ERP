
import frappe

from frappe import _
from frappe.utils import add_days, flt, getdate

from tin_management.tin_management.dashboard_chart_source.tin_inventory_balance.tin_inventory_balance import (
    WEIGHT_PRECISION,
    resolve_chart,
    resolve_date_range,
    validate_filters,
    get_base_filters,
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
    refresh=None,
):
    """Return daily incoming and outgoing stock quantities."""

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

    entries = get_movement_entries(
        filters,
        from_date,
        to_date,
    )

    return build_daily_movement(
        from_date,
        to_date,
        entries,
    )


def get_movement_entries(filters, from_date, to_date):
    """Fetch stock movements within the requested period."""

    ledger_filters = get_base_filters(filters)

    ledger_filters["posting_date"] = [
        "between",
        [from_date, to_date],
    ]

    return frappe.get_list(
        "Stock Ledger Entry",
        fields=[
            "posting_date",
            "actual_qty",
        ],
        filters=ledger_filters,
        order_by=(
            "posting_datetime asc, "
            "creation asc, name asc"
        ),
        limit_page_length=0,
    )


def build_daily_movement(from_date, to_date, entries):
    """Aggregate incoming and outgoing stock per day."""

    daily_movements = {}

    for entry in entries:
        posting_date = getdate(entry.posting_date)
        actual_qty = flt(entry.actual_qty)

        if posting_date not in daily_movements:
            daily_movements[posting_date] = {
                "incoming": 0.0,
                "outgoing": 0.0,
            }

        if actual_qty > 0:
            daily_movements[posting_date]["incoming"] += actual_qty

        elif actual_qty < 0:
            daily_movements[posting_date]["outgoing"] += abs(
                actual_qty
            )

    labels = []
    incoming_values = []
    outgoing_values = []

    current_date = getdate(from_date)

    while current_date <= getdate(to_date):

        movement = daily_movements.get(
            current_date,
            {
                "incoming": 0.0,
                "outgoing": 0.0,
            },
        )

        labels.append(
            current_date.strftime("%d %b %Y")
        )

        incoming_values.append(
            flt(
                movement["incoming"],
                WEIGHT_PRECISION,
            )
        )

        outgoing_values.append(
            flt(
                movement["outgoing"],
                WEIGHT_PRECISION,
            )
        )

        current_date = getdate(
            add_days(current_date, 1)
        )

    return {
        "labels": labels,
        "datasets": [
            {
                "name": _("Incoming (Kg)"),
                "values": incoming_values,
            },
            {
                "name": _("Outgoing (Kg)"),
                "values": outgoing_values,
            },
        ],
        "type": "bar",
        "colors": [
            "#16A34A",
            "#DC2626",
        ],
    }
