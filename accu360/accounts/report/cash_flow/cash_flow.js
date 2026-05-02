// Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.require("assets/accu360/js/financial_statements.js", function() {
	daffy.query_reports["Cash Flow"] = $.extend({},
		accu360.financial_statements);

	accu360.utils.add_dimensions('Cash Flow', 10);

	// The last item in the array is the definition for Presentation Currency
	// filter. It won't be used in cash flow for now so we pop it. Please take
	// of this if you are working here.

	daffy.query_reports["Cash Flow"]["filters"].splice(5, 1);

	daffy.query_reports["Cash Flow"]["filters"].push(
		{
			"fieldname": "accumulated_values",
			"label": __("Accumulated Values"),
			"fieldtype": "Check"
		},
		{
			"fieldname": "include_default_book_entries",
			"label": __("Include Default Book Entries"),
			"fieldtype": "Check",
			"default": 1
		}
	);
});