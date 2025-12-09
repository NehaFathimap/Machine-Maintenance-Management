// Copyright (c) 2025, Neha fathima and contributors
// For license information, please see license.txt

frappe.ui.form.on("Maintenance Log", {
    service_parts_add(frm) {
        compute_total_cost(frm);
    },
    service_parts_remove(frm) {
        compute_total_cost(frm);
    },
    onload(frm) {
        if(frm.is_new() && !frm.doc.maintenance_date) {
            frm.set_value("maintenance_date", frappe.datetime.get_today());
        }
        check_overdue(frm);
    },

    refresh(frm) {
        check_overdue(frm);
        if(frm.doc.status !== "Completed") {
            frm.add_custom_button("Mark Completed", () => {
                frm.set_value("status", "Completed");
                frm.set_value("maintenance_date", frappe.datetime.get_today());
                frm.save(); 
            });
        }
    },

    maintenance_date(frm) {
        check_overdue(frm);
    },

    status(frm) {
        check_overdue(frm);
    }
});

function compute_total_cost(frm) {
    let total = 0;
    (frm.doc.service_parts || []).forEach(d => {
        total += d.amount || 0;
    });
    frm.set_value("total_cost", total);
    frm.refresh_field("total_cost");
}



frappe.ui.form.on("Service Parts", {
    quantity(frm, cdt, cdn) {
        calculate_amount(cdt, cdn, frm);
    },
    rate(frm, cdt, cdn) {
        calculate_amount(cdt, cdn, frm);
    },
    service_parts_add(frm) {
        compute_total_cost(frm);
    },
    service_parts_remove(frm) {
        compute_total_cost(frm);
    }
});

function calculate_amount(cdt, cdn, frm) {
    let row = locals[cdt][cdn];
    row.amount = (row.quantity || 0) * (row.rate || 0);
    frappe.model.set_value(cdt, cdn, "amount", row.amount);
    compute_total_cost(frm);
}

function check_overdue(frm) {
    if(frm.doc.status !== "Completed" && frm.doc.maintenance_date) {
        let today = frappe.datetime.get_today();
        if(frappe.datetime.str_to_obj(frm.doc.maintenance_date) <= frappe.datetime.str_to_obj(today)) {
            frm.set_value("status", "Overdue");
        }
    }
}
