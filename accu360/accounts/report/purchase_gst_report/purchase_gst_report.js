// Copyright (c) 2016, NanoInformatics and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Purchase GST Report"] = {
"filters": [
{
"fieldname":"start_date",
"label": __("Start Date"),
"fieldtype": "Date",
"default": daffy.datetime.month_start()
},
{
"fieldname":"end_date",
"label": __("End Date"),
"fieldtype": "Date",
"default": daffy.datetime.month_end()
},
{
"fieldname":"company",
"label": __("Company"),
"fieldtype": "Link",
"options": "Company",
"default": daffy.defaults.get_user_default("Company")
}
]
}