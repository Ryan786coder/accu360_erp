// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.require("assets/accu360/js/purchase_trends_filters.js", function() {
	daffy.query_reports["Purchase Receipt Trends"] = {
		filters: accu360.get_purchase_trends_filters()
	}
});

