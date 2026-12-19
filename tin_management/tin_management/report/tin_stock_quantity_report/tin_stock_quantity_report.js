
frappe.query_reports["Tin Stock Quantity Report"] = {

    filters: [
        {
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            default: frappe.defaults.get_user_default(
                "Company"
            ),
            reqd: 1
        },
        {
            fieldname: "warehouse",
            label: __("Warehouse"),
            fieldtype: "Link",
            options: "Warehouse",
            reqd: 1,

            get_query: function () {
                return {
                    filters: {
                        company: frappe.query_report
                            .get_filter_value("company"),

                        is_group: 0
                    }
                };
            }
        },
        {
            fieldname: "item_code",
            label: __("Item"),
            fieldtype: "Link",
            options: "Item",

            get_query: function () {
                return {
                    filters: {
                        is_stock_item: 1,
                        disabled: 0
                    }
                };
            }
        }
    ]

};
