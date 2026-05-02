// Copyright (c) 2016, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Material Requirements Planning"] = {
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
			"fieldname":"type",
			"label": __("Weekly/Monthly"),
			"fieldtype": "Select",
			"options": ["Weekly","Monthly"]
		},
		{
			"fieldname":"item",
			"label": __("Item"),
			"fieldtype": "Link",
			"options": "Item"
		},
		{
			"fieldname":"item_group",
			"label": __("Item Group"),
			"fieldtype": "Link",
			"options": "Item Group",
			"reqd": 1
		},
		{
			"fieldname":"include_sales_quotation",
			"label": __("Include Sales Quotation"),
			"fieldtype": "Check"
		},
		{
			"fieldname":"include_purchase_quotation",
			"label": __("Include Purchase Quotation"),
			"fieldtype": "Check"
		}
	],
    	
	"tree": true,
    	"name_field": "account",
    	"parent_field": "parent_account",
    	"initial_depth": 0,

	"formatter": function(value, row, column, data, default_formatter) {
		value2 = default_formatter(value, row, column, data);

        	if(column.fieldname == "ending_stock"){
			if(parseInt(value) < 0){
				value2 = '<b style="font-weight: 700; color: red;">'+value2+'</b>';
			}
			if(parseInt(value) > 0){
				value2 = '<b style="font-weight: 700; color: darkgreen;">'+value2+'</b>';
			}
        	}

		if(column.fieldname.endsWith("-Stock")){
			if(parseInt(value) < 0){
				value2 = '<b style="font-weight: 700; color: #c74a4e;">'+value2+'</b>';
			}
			if(parseInt(value) > 0){
				value2 = '<b style="font-weight: 700; color: #489945;">'+value2+'</b>';
			}
        	}

        	return value2;
    },


}
