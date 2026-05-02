// Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Leave Policy', {
	refresh: function(frm)
	{
		if(!frm.is_new()) {
			frm.add_custom_button(__('Assign Leave Policy'), function () {
				frm.trigger("assign_leave_policy");
			});
	
		}

	},

	assign_leave_policy: function(frm) {
		var d = new daffy.ui.Dialog({
			title: __('Assign Leave Policy'),
			fields: [
				{
					"label": "Filter Employees By (Optional)",
					"fieldname": "sec_break",
					"fieldtype": "Section Break",
				},
				{
					"label": "Employee Grade",
					"fieldname": "grade",
					"fieldtype": "Link",
					"options": "Employee Grade"
				},
				{
					"label": "Department",
					"fieldname": "department",
					"fieldtype": "Link",
					"options": "Department"
				},
				{
					"fieldname": "col_break",
					"fieldtype": "Column Break",
				},
				{
					"label": "Designation",
					"fieldname": "designation",
					"fieldtype": "Link",
					"options": "Designation"
				},
				{
					"label": "Employee",
					"fieldname": "employee",
					"fieldtype": "Link",
					"options": "Employee"
				},
				{
					"fieldname": "sec_break",
					"fieldtype": "Section Break",
				}
				
			],
			primary_action: function() {
				var data = d.get_values();

				daffy.show_alert({
    					message:__('Assigning ! Please wait !'),
    					indicator:'yello'
				}, 5);

				daffy.call({
					doc: frm.doc,
					method: "assign_leave_policy",
					args: data,
					callback: function(r) {
						if(!r.exc) {
							d.hide();
							frm.reload_doc();
						}
						if(r.message){
							daffy.show_alert({
    								message:__('Leave Policy Assigned'),
    								indicator:'green'
							}, 5);
						}
					}
				});
			},
			primary_action_label: __('Assign')
		});
		d.show();
	}
});

daffy.ui.form.on('Leave Policy Detail',{
	leave_type: function(frm, cdt, cdn) {
		var child = locals[cdt][cdn];
		if(child.leave_type){
			daffy.call({
				method: "daffy.client.get_value",
				args: {
					doctype: "Leave Type",
					fieldname: "max_leaves_allowed",
					filters: { name: child.leave_type }
				},
				callback: function(r) {
					if (r.message) {
						child.annual_allocation = r.message.max_leaves_allowed;
						refresh_field("leave_policy_details");
					}
				}
			});
		}
		else{
			child.annual_allocation = "";
			refresh_field("leave_policy_details");
		}
	}
});
