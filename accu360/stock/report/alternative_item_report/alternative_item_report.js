// Copyright (c) 2016, NanoInformatics and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Alternative Item Report"] = {
	"filters": [
		{
			"fieldname":"company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": daffy.defaults.get_user_default("Company")
		},
		{
			"fieldname":"warehouse",
			"label": __("Warehouse"),
			"fieldtype": "Link",
			"options": "Warehouse",
			"default": ""
		}
	],
    "tree": true,
    "name_field": "item_alternative",
    "parent_field": "item_code",
    "initial_depth": 1


}
