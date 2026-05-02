// Copyright (c) 2016, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Fuel Consumption Hour Wise Report"] = {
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
			"fieldname":"vehicle",
			"label": __("Vehicle / Machinary"),
			"fieldtype": "Link",
			"options": "Vehicle",
			"reqd": 1,

			"get_query" : function(){
				return{
					"doctype": "Vehicle",
					"filters":{
						"consumption_type":"Hour",
					}
				}
			}
		},
		{
			"fieldname":"company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": daffy.defaults.get_user_default("Company"),
			"reqd": 1
		}
	]
};
