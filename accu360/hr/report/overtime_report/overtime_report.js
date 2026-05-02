daffy.query_reports["Overtime Report"] = {
	"filters": [
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.month_start(),
			"width": "60px",
			"reqd":1
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.month_end(),
			"width": "60px",
			"reqd":1
		},
 ]
}
