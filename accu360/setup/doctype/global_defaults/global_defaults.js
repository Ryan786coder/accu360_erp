// Copyright (c) 2018, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.ui.form.on('Global Defaults', {
	onload: function(frm) {
		frm.trigger('get_distance_uoms');
	},
	validate: function(frm) {
		frm.call('get_defaults', null, r => {
			daffy.sys_defaults = r.message;
		})

		if(frm.doc.company_pan){
			var pattern = new RegExp("(^[A-Z]{5}[0-9]{4}[A-Z]{1})$");
			var result = pattern.test(frm.doc.company_pan);
			if (result == false){
				daffy.msgprint(__("PAN not in valid format !"));
    				daffy.validated = false;
			}
		}
	},
	get_distance_uoms: function (frm) {
		let units = [];

		daffy.call({
			method: "daffy.client.get_list",
			args: {
				doctype: "UOM Conversion Factor",
				filters: { "category": __("Length") },
				fields: ["to_uom"],
				limit_page_length: 500
			},
			callback: function (r) {
				r.message.forEach(row => units.push(row.to_uom));
			}
		});
		frm.set_query("default_distance_unit", function () {
			return { filters: { "name": ["IN", units] } };
		});
	}
});
