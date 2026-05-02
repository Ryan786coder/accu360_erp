// Copyright (c) 2018, Frappe and contributors
// For license information, please see license.txt

daffy.ui.form.on('Quality Meeting', {
	onload: function(frm){
		frm.set_value("date", daffy.datetime.get_today());
		frm.refresh();
	}
});
