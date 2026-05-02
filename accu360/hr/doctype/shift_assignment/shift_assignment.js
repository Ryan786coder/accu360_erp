// Copyright (c) 2018, daffy Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Shift Assignment', {
	refresh: function(frm) {

	},
	on_submit: function(frm) {
        daffy.call({
            "method": "daffy.client.set_value",
            "args": {
                "doctype": "Employee",
                "name": frm.doc.employee,
                "fieldname": "not_auto_shift",
                "value": 1
            }
        })
       },

	before_cancel: function(frm) {
        daffy.call({
            "method": "daffy.client.set_value",
            "args": {
                "doctype": "Employee",
                "name": frm.doc.employee,
                "fieldname": "not_auto_shift",
                "value": 0
            }
        })
       }
});
