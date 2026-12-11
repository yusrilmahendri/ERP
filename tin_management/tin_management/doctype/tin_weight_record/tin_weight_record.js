// Copyright (c) 2026, Yusril Mahendri and contributors
// For license information, please see license.txt


// Copyright (c) 2026, Yusril Mahendri and contributors
// For license information, please see license.txt

frappe.ui.form.on("Tin Weight Record", {

    gross_weight(frm) {
        calculate_net_weight(frm);
    },

    tare_weight(frm) {
        calculate_net_weight(frm);
    }

});


function calculate_net_weight(frm) {
    const gross = flt(frm.doc.gross_weight);
    const tare = flt(frm.doc.tare_weight);

    if (gross < 0 || tare < 0 || tare > gross) {
        frm.set_value("net_weight", 0);

        frappe.show_alert({
            message: __("Invalid weight measurement"),
            indicator: "red"
        });

        return;
    }

    const net = flt(gross - tare, 3);

    frm.set_value("net_weight", net);
}

