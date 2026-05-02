// Copyright (c) 2016, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

daffy.query_reports["Payment Summary Report"] = {
	"filters": [
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.add_months(daffy.datetime.get_today(), -1),
			"width": "80"
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": daffy.datetime.get_today()
		},
		{
			"fieldname":"payment_type",
			"label": __("Payment Type"),
			"fieldtype": "Select",
			"options": " \nReceive\nPay\nInternal Transfer"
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
		}

	]
};
