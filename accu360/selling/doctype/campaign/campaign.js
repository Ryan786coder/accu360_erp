// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.ui.form.on("Campaign", "refresh", function(frm) {
	accu360.toggle_naming_series();
	if(frm.doc.__islocal) {
		frm.toggle_display("naming_series", daffy.boot.sysdefaults.campaign_naming_by=="Naming Series");
	}
	else{
		cur_frm.add_custom_button(__("View Leads"), function() {
			daffy.route_options = {"source": "Campaign","campaign_name": frm.doc.name}
			daffy.set_route("List", "Lead");
		}, "fa fa-list", true);
	}
})
