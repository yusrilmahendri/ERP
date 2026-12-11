
// Copyright (c) 2026, Yusril Mahendri and contributors
// For license information, please see license.txt

(function () {
    const parentDoctypes = [
        "Purchase Receipt",
        "Delivery Note"
    ];

    const childDoctypes = [
        "Purchase Receipt Item",
        "Delivery Note Item"
    ];

    // Parent document events
    parentDoctypes.forEach(function (doctype) {
        frappe.ui.form.on(doctype, {
            setup(frm) {
                frm.set_query(
                    "custom_tin_weight_record",
                    "items",
                    function (doc, cdt, cdn) {
                        const row = locals[cdt][cdn];

                        return {
                            filters: {
                                docstatus: 1,
                                company: frm.doc.company || "",
                                item_code: row.item_code || ""
                            }
                        };
                    }
                );
            },

            async company(frm) {
                for (const row of frm.doc.items || []) {
                    if (row.custom_tin_weight_record) {
                        await frappe.model.set_value(
                            row.doctype,
                            row.name,
                            "custom_tin_weight_record",
                            ""
                        );
                    }
                }
            }
        });
    });

    // Child table events
    childDoctypes.forEach(function (doctype) {
        frappe.ui.form.on(doctype, {
            async custom_tin_weight_record(frm, cdt, cdn) {
                await load_weight_record(frm, cdt, cdn);
            },

            async item_code(frm, cdt, cdn) {
                const row = locals[cdt][cdn];

                if (row.custom_tin_weight_record) {
                    await frappe.model.set_value(
                        cdt,
                        cdn,
                        "custom_tin_weight_record",
                        ""
                    );
                }
            }
        });
    });

    async function load_weight_record(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        const recordName = row.custom_tin_weight_record;

        await clear_weight_fields(cdt, cdn);

        if (!recordName) {
            return;
        }

        try {
            const response = await frappe.db.get_value(
                "Tin Weight Record",
                recordName,
                [
                    "gross_weight",
                    "tare_weight",
                    "net_weight",
                    "weight_uom",
                    "company",
                    "item_code",
                    "docstatus"
                ]
            );

            const currentRow = locals[cdt]?.[cdn];

            // Ignore outdated requests
            if (
                !currentRow ||
                currentRow.custom_tin_weight_record !== recordName
            ) {
                return;
            }

            const record = response.message;

            if (
                !record ||
                record.docstatus !== 1 ||
                record.company !== frm.doc.company ||
                record.item_code !== currentRow.item_code ||
                !record.weight_uom
            ) {
                frappe.msgprint(
                    __("Invalid Tin Weight Record.")
                );

                await frappe.model.set_value(
                    cdt,
                    cdn,
                    "custom_tin_weight_record",
                    ""
                );

                return;
            }

            await frappe.model.set_value(cdt, cdn, {
                custom_gross_weight: record.gross_weight,
                custom_tare_weight: record.tare_weight,
                custom_net_weight: record.net_weight,
                custom_weight_uom: record.weight_uom
            });

            frappe.show_alert({
                message: __("Weight record loaded successfully"),
                indicator: "green"
            });

        } catch (error) {
            console.error(error);

            const currentRow = locals[cdt]?.[cdn];

            if (
                currentRow &&
                currentRow.custom_tin_weight_record === recordName
            ) {
                await frappe.model.set_value(
                    cdt,
                    cdn,
                    "custom_tin_weight_record",
                    ""
                );

                frappe.msgprint(
                    __("Unable to load Tin Weight Record.")
                );
            }
        }
    }

    async function clear_weight_fields(cdt, cdn) {
        await frappe.model.set_value(cdt, cdn, {
            custom_gross_weight: 0,
            custom_tare_weight: 0,
            custom_net_weight: 0,
            custom_weight_uom: ""
        });
    }
})();
