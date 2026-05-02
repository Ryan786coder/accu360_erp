// Copyright (c) 2018, Frappe and contributors
// For license information, please see license.txt

daffy.ui.form.on('Quality Goal', {
	refresh: function(frm) {
		frm.doc.created_by = daffy.session.user;
	}
});
