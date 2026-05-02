// Copyright (c)  2021, Nano Informatics Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.query_reports["Stock General Ledger"] = {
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
			"fieldname":"finance_book",
			"label": __("Finance Book"),
			"fieldtype": "Link",
			"options": "Finance Book"
		},
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.add_months(daffy.datetime.get_today(), -1),
			"reqd": 1,
			"width": "60px"
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.get_today(),
			"reqd": 1,
			"width": "60px"
		},
		{
			"fieldname":"account",
			"label": __("Account"),
			"fieldtype": "Link",
			"options": "Account",
			"get_query": function() {
				var company = daffy.query_report.get_filter_value('company');
				return {
					"doctype": "Account",
					"filters": {
						"company": company,
					}
				}
			}
		},
		{
			"fieldname":"voucher_no",
			"label": __("Voucher No"),
			"fieldtype": "Data",
			on_change: function() {
				daffy.query_report.set_filter_value('group_by', "");
			}
		},
		{
			"fieldtype": "Break",
		},
		{
			"fieldname":"party_type",
			"label": __("Party Type"),
			"fieldtype": "Link",
			"options": "Party Type",
			"default": "",
			on_change: function() {
				daffy.query_report.set_filter_value('party', "");
			}
		},
		{
			"fieldname":"party",
			"label": __("Party"),
			"fieldtype": "MultiSelectList",
			get_data: function(txt) {
				if (!daffy.query_report.filters) return;

				let party_type = daffy.query_report.get_filter_value('party_type');
				if (!party_type) return;

				return daffy.db.get_link_options(party_type, txt);
			},
			on_change: function() {
				var party_type = daffy.query_report.get_filter_value('party_type');
				var parties = daffy.query_report.get_filter_value('party');

				if(!party_type || parties.length === 0 || parties.length > 1) {
					daffy.query_report.set_filter_value('party_name', "");
					daffy.query_report.set_filter_value('tax_id', "");
					return;
				} else {
					var party = parties[0];
					var fieldname = accu360.utils.get_party_name(party_type) || "name";
					daffy.db.get_value(party_type, party, fieldname, function(value) {
						daffy.query_report.set_filter_value('party_name', value[fieldname]);
					});

					if (party_type === "Customer" || party_type === "Supplier") {
						daffy.db.get_value(party_type, party, "tax_id", function(value) {
							daffy.query_report.set_filter_value('tax_id', value["tax_id"]);
						});
					}
				}
			}
		},
		{
			"fieldname":"party_name",
			"label": __("Party Name"),
			"fieldtype": "Data",
			"hidden": 1
		},
		{
			"fieldname":"group_by",
			"label": __("Group by"),
			"fieldtype": "Select",
			"options": ["", __("Group by Voucher"), __("Group by Voucher (Consolidated)"),
				__("Group by Account"), __("Group by Party")],
			"default": __("Group by Voucher (Consolidated)")
		},
		{
			"fieldname":"tax_id",
			"label": __("Tax Id"),
			"fieldtype": "Data",
			"hidden": 1
		},
		{
			"fieldname": "presentation_currency",
			"label": __("Currency"),
			"fieldtype": "Select",
			"options": accu360.get_presentation_currency_list()
		},
		{
			"fieldname":"cost_center",
			"label": __("Cost Center"),
			"fieldtype": "MultiSelectList",
			get_data: function(txt) {
				return daffy.db.get_link_options('Cost Center', txt);
			}
		},
		{
			"fieldname":"project",
			"label": __("Project"),
			"fieldtype": "MultiSelectList",
			get_data: function(txt) {
				return daffy.db.get_link_options('Project', txt);
			}
		},
		{
			"fieldname": "show_opening_entries",
			"label": __("Show Opening Entries"),
			"fieldtype": "Check"
		},
		{
			"fieldname": "include_default_book_entries",
			"label": __("Include Default Book Entries"),
			"fieldtype": "Check"
		}
	],

	/*
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);

		console.log(row, "\n\n\n");

		try{
			
			if (column.id == "account" || column.id == "debit" || column.id == "credit"){
				console.log(data['account']);
				value = "<span style='color: #3b3b3b;font-weight:bold'>" + value + "</span>";
			
			}
			return value
		}
		catch{
			}
	},

	*/

	"tree": true,
	"name_field": "item",
	"parent_field": "voucher_no",
	"initial_depth": 3

	

}

accu360.dimension_filters.forEach((dimension) => {
	daffy.query_reports["Stock General Ledger"].filters.splice(15, 0 ,{
		"fieldname": dimension["fieldname"],
		"label": __(dimension["label"]),
		"fieldtype": "Link",
		"options": dimension["document_type"]
	});
});

