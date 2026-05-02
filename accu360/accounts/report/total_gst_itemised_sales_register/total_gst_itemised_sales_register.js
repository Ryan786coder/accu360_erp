// Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.query_reports["Total GST Itemised Sales Register"] = {
	"filters": [
		{
			"fieldname": "date_range",
			"label": __("Date Range"),
			"fieldtype": "DateRange",
			"default": [daffy.datetime.add_months(daffy.datetime.get_today(),-1), daffy.datetime.get_today()],
			"reqd": 1
		},
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": daffy.defaults.get_user_default("Company")
		}
		
	],
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && data.bold) {
			value = value.bold();

		}
		return value;
	}
}