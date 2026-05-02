// Copyright (c) 2016, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Asset Maintenance Report"] = {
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
			"label": __("Asset/Asset Maintenance"),
			"fieldtype": "Link",
			"options": "Asset"
		},
	],
    "tree": true,
    "name_field": "account",
    "parent_field": "parent_account",
    "initial_depth": 0


}
