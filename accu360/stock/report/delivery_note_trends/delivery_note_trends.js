// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.require("assets/accu360/js/sales_trends_filters.js", function() {
	daffy.query_reports["Delivery Note Trends"] = {
		filters: accu360.get_sales_trends_filters()
	}
});

