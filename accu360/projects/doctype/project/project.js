// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt
daffy.ui.form.on("Project", {
	setup(frm) {
		frm.make_methods = {
			'Timesheet': () => {
				open_form(frm, "Timesheet", "Timesheet Detail", "time_logs");
			},
			'Purchase Order': () => {
				open_form(frm, "Purchase Order", "Purchase Order Item", "items");
			},
			
		};
	},
	onload: function (frm) {
		var so = daffy.meta.get_docfield("Project", "sales_order");
		so.get_route_options_for_new_doc = function (field) {
			if (frm.is_new()) return;
			return {
				"customer": frm.doc.customer,
				"project_name": frm.doc.name
			};
		};

		frm.set_query('customer', 'accu360.controllers.queries.customer_query');

		frm.set_query("user", "users", function () {
			return {
				query: "accu360.projects.doctype.project.project.get_users_for_project"
			};
		});

		// sales order
		frm.set_query('sales_order', function () {
			var filters = {
				'project': ["in", frm.doc.__islocal ? [""] : [frm.doc.name, ""]]
			};

			if (frm.doc.customer) {
				filters["customer"] = frm.doc.customer;
			}

			return {
				filters: filters
			};
		});
	},

	refresh: function (frm) {
		if (frm.doc.__islocal) {
			frm.web_link && frm.web_link.remove();
		} else {
			frm.add_web_link("/projects?project=" + encodeURIComponent(frm.doc.name));

			frm.trigger('show_dashboard');
		}
		frm.events.set_buttons(frm);

		frm.fields_dict['project_expense'].grid.get_field('account').get_query = function(doc, cdt, cdn) {
        	var child = locals[cdt][cdn];
        	return {    
            		filters:[
               			 ['root_type', '=', "Expense"]
            			]
    			}
    		}
	},

	set_buttons: function(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__('Duplicate Project with Tasks'), () => {
				frm.events.create_duplicate(frm);
			});

			frm.add_custom_button(__('Completed'), () => {
				frm.events.set_status(frm, 'Completed');
			}, __('Set Status'));

			frm.add_custom_button(__('Cancelled'), () => {
				frm.events.set_status(frm, 'Cancelled');
			}, __('Set Status'));

			if (daffy.model.can_read("Task")) {
				frm.add_custom_button(__("Gantt Chart"), function () {
					daffy.route_options = {
						"project": frm.doc.name
					};
					daffy.set_route("List", "Task", "Gantt");
				});

				frm.add_custom_button(__("Kanban Board"), () => {
					daffy.call('accu360.projects.doctype.project.project.create_kanban_board_if_not_exists', {
						project: frm.doc.project_name
					}).then(() => {
						daffy.set_route('List', 'Task', 'Kanban', frm.doc.project_name);
					});
				});
			}
		}
	},

	create_duplicate: function(frm) {
		return new Promise(resolve => {
			daffy.prompt('Project Name', (data) => {
				daffy.xcall('accu360.projects.doctype.project.project.create_duplicate_project',
					{
						prev_doc: frm.doc,
						project_name: data.value
					}).then(() => {
					daffy.set_route('Form', "Project", data.value);
					daffy.show_alert(__("Duplicate project has been created"));
				});
				resolve();
			});
		});
	},

	set_status: function(frm, status) {
		daffy.confirm(__('Set Project and all Tasks to status {0}?', [status.bold()]), () => {
			daffy.xcall('accu360.projects.doctype.project.project.set_project_status',
				{project: frm.doc.name, status: status}).then(() => { /* page will auto reload */ });
		});
	},

	collect_progress: function(frm) {
		frm.set_df_property("message", "reqd", frm.doc.collect_progress);
	}
});

function open_form(frm, doctype, child_doctype, parentfield) {
	daffy.model.with_doctype(doctype, () => {
		let new_doc = daffy.model.get_new_doc(doctype);

		// add a new row and set the project
		let new_child_doc = daffy.model.get_new_doc(child_doctype);
		new_child_doc.project = frm.doc.name;
		new_child_doc.parent = new_doc.name;
		new_child_doc.parentfield = parentfield;
		new_child_doc.parenttype = doctype;
		new_doc[parentfield] = [new_child_doc];

		daffy.ui.form.make_quick_entry(doctype, null, null, new_doc);
	});

}
