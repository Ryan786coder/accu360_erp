// Copyright (c) 2016, NanoInformatics and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Document Summary"] = {
	"filters": [

		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.get_today()
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.get_today()
		},
		{
			"fieldname":"branch",
			"label": __("Branch"),
			"fieldtype": "Link",
			"reqd": 1,
			"options": "Branch"
		}

	]
};