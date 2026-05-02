// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// render
daffy.listview_settings['Gate Pass'] = {
	add_fields: ["gate_status"],
	has_indicator_for_draft: 1,
	get_indicator: function(doc) {
		if (doc.gate_status=="Pending") {
			return [__(doc.gate_status), "orange", "status,=," + doc.gate_status];
		} else if (doc.gate_status=="In Process") {
			return [__(doc.gate_status), "green", "status,=," + doc.gate_status];		
		} else if (doc.gate_status=="Completed") {
			return [__(doc.gate_status), "black", "status,=," + doc.gate_status];		
		} 
}
};