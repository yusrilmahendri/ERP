
frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Tin Inventory Balance"] = {
    method: "tin_management.tin_management.dashboard_chart_source.tin_inventory_balance.tin_inventory_balance.get",

    filters: [
        {
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            default: frappe.defaults.get_user_default("Company"),
            reqd: 1,
        },
        {
            fieldname: "item_code",
            label: __("Item Code"),
            fieldtype: "Link",
            options: "Item",
            reqd: 1,
        },
        {
            fieldname: "warehouse",
            label: __("Warehouse"),
            fieldtype: "Link",
            options: "Warehouse",
            reqd: 1,
        },
    ],
};
