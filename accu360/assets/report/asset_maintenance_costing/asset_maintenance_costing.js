// Copyright (c) 2016, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Asset Maintenance Costing"] = {
	"filters": [
		{
			"fieldname":"company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": daffy.defaults.get_user_default("Company"),
			"reqd": 1
		},
		{
			"fieldname":"asset",
			"label": __("Asset"),
			"fieldtype": "Link",
			"options": "Asset"
		},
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
		}
     ],
    "tree": true,
    "name_field": "account",
    "parent_field": "parent_account",
    "initial_depth": 0,

    "formatter": function(value, row, column, data, default_formatter) {
	value2 = default_formatter(value, row, column, data);

        if(column.fieldname == "total_cost"){
            value2 = '<b style="font-weight: 700;">'+value2+'</b>';
        }
	 if(column.fieldname == "completion_date"){
            value2 = '<b style="color: darkgreen;">'+value2+'</b>';
        }

        return value2;
    },


};
