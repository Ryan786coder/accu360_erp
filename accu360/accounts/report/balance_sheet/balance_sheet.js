// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.require("assets/accu360/js/financial_statements.js", function() {
	daffy.query_reports["Balance Sheet"] = $.extend({}, accu360.financial_statements);

	accu360.utils.add_dimensions('Balance Sheet', 10);

	daffy.query_reports["Balance Sheet"]["filters"].push({
		"fieldname": "accumulated_values",
		"label": __("Accumulated Values"),
		"fieldtype": "Check",
		"default": 1
	});

	daffy.query_reports["Balance Sheet"]["filters"].push({
		"fieldname": "include_default_book_entries",
		"label": __("Include Default Book Entries"),
		"fieldtype": "Check",
		"default": 1
	});
});
