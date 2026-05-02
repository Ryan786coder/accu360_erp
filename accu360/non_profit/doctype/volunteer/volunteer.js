// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Volunteer', {
	refresh: function(frm) {

		daffy.dynamic_link = {doc: frm.doc, fieldname: 'name', doctype: 'Volunteer'};

		frm.toggle_display(['address_html','contact_html'], !frm.doc.__islocal);

		if(!frm.doc.__islocal) {
			daffy.contacts.render_address_and_contact(frm);
		} else {
			daffy.contacts.clear_address_and_contact(frm);
		}
	}
});
