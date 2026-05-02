// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Gross and Net Profit Report"] = {
	"filters": [

	]
}
daffy.require("assets/accu360/js/financial_statements.js", function() {
	daffy.query_reports["Gross and Net Profit Report"] = $.extend({},
		accu360.financial_statements);

	daffy.query_reports["Gross and Net Profit Report"]["filters"].push(
		{
			"fieldname": "project",
			"label": __("Project"),
			"fieldtype": "MultiSelectList",
			get_data: function(txt) {
				return daffy.db.get_link_options('Project', txt);
			}
		},
		{
			"fieldname": "accumulated_values",
			"label": __("Accumulated Values"),
			"fieldtype": "Check"
		}
	);
});
