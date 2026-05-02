// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// render
daffy.listview_settings['Internal Delivery Trip'] = {
	add_fields: ["trip_status"],
	has_indicator_for_draft: 1,
	get_indicator: function(doc) {
		if (doc.trip_status=="Pending") {
			return [__(doc.trip_status), "orange", "status,=," + doc.trip_status];		
		} else if (doc.trip_status=="In Schedule") {
			return [__(doc.trip_status), "blue", "status,=," + doc.trip_status];		
		} else if (doc.trip_status=="In Transit") {
			return [__(doc.trip_status), "green", "status,=," + doc.trip_status];		
		} else if (doc.trip_status=="Completed") {
			return [__(doc.trip_status), "black", "status,=," + doc.trip_status];		
		} 
}
};