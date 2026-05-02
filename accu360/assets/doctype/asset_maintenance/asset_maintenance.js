// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Asset Maintenance', {
	setup: (frm) => {
		frm.set_query("assign_to", "asset_maintenance_tasks", function(doc) {
			return {
				query: "accu360.assets.doctype.asset_maintenance.asset_maintenance.get_team_members",
				filters: {
					maintenance_team: doc.maintenance_team
				}
			};
		});

		frm.set_indicator_formatter('maintenance_status',
			function(doc) {
				let indicator = 'blue';
				if (doc.maintenance_status == 'Overdue') {
					indicator = 'orange';
				}
				if (doc.maintenance_status == 'Cancelled') {
					indicator = 'red';
				}
				return indicator;
			}
		);
	},

	refresh: (frm) => {
		if(!frm.is_new()) {
			frm.trigger('make_dashboard');
		}

		frm.set_query("asset_name", function() {
        	return {
            		"filters": {
                		"docstatus": "1",
				"status": "Submitted"
            		  }
        		};
    		});



		// ------------------ Popup for Meter Reading ------------------
		
		var tasks = [];
		$.each(frm.doc.asset_maintenance_tasks, function(index, row){
			if(row.periodicity == "On Meter Reading"){
				tasks.push(row.maintenance_task);
			}
		});

		if(tasks.length > 0){
		  frm.add_custom_button(__("Meter Reading Entry"), function() {
		  	let d = new daffy.ui.Dialog({
    				title: 'Meter Reading Entry',
    				fields: [{
            					label: 'Select Task',
            					fieldname: 'task',
            					fieldtype: 'Select',
						options: tasks,
						reqd: 1
        				},
        				{
            					label: 'Meter Reading',
            					fieldname: 'meter_reading',
            					fieldtype: 'Float',
						reqd: 1
        				}],
    				primary_action_label: 'Submit',
    				primary_action(values) {
        				daffy.call({
						doc: frm.doc,
						method: 'create_meter_reading_log',
						args: {
							'docname': values.task,
							'meter_reading': values.meter_reading
						},
						callback: function(r) {
						}
					});
        				d.hide();
    				}
			});
			d.show();

		  }).addClass("btn-primary");
		}


	},
	make_dashboard: (frm) => {
		if(!frm.is_new()) {
			daffy.call({
				method: 'accu360.assets.doctype.asset_maintenance.asset_maintenance.get_maintenance_log',
				args: {asset_name: frm.doc.asset_name},
				callback: (r) => {
					if(!r.message) {
						return;
					}
					var section = frm.dashboard.add_section(`<h5 style="margin-top: 0px;">
						${ __("Maintenance Log") }</a></h5>`);
					var rows = $('<div></div>').appendTo(section);
					// show
					(r.message || []).forEach(function(d) {
						$(`<div class='row' style='margin-bottom: 10px;'>
							<div class='col-sm-3 small'>
								<a onclick="daffy.set_route('List', 'Asset Maintenance Log', 
									{'asset_name': '${d.asset_name}','maintenance_status': '${d.maintenance_status}' });">
									${d.maintenance_status} <span class="badge">${d.count}</span>
								</a>
							</div>
						</div>`).appendTo(rows);
					});
					frm.dashboard.show();
				}
			});
		}
	}
});

daffy.ui.form.on('Asset Maintenance Task', {
	start_date: (frm, cdt, cdn)  => {
		get_next_due_date(frm, cdt, cdn);
	},
	periodicity: (frm, cdt, cdn)  => {
		get_next_due_date(frm, cdt, cdn);
	},
	last_completion_date: (frm, cdt, cdn)  => {
		get_next_due_date(frm, cdt, cdn);
	},
	end_date: (frm, cdt, cdn)  => {
		get_next_due_date(frm, cdt, cdn);
	},
	multiplied_by_1: (frm, cdt, cdn)  => {
		get_next_due_date(frm, cdt, cdn);
	}
});

var get_next_due_date = function (frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	if (d.start_date && d.periodicity) {
		return daffy.call({
			method: 'accu360.assets.doctype.asset_maintenance.asset_maintenance.calculate_next_due_date_',
			args: {
				start_date: d.start_date,
				multiplied_by: d.multiplied_by_1,
				periodicity: d.periodicity,
				end_date: d.end_date,
				last_completion_date: d.last_completion_date,
				next_due_date: d.next_due_date
			},
			callback: function(r) {
				if (r.message) {
					daffy.model.set_value(cdt, cdn, "next_due_date", r.message);
				}
				else {
					daffy.model.set_value(cdt, cdn, "next_due_date", "");
				}
			}
		});
	}
};

//sub item link in asset maintenance

daffy.ui.form.on('Asset Maintenance', {
	refresh(frm) {
	    let items =[];

        daffy.call({
    method: 'daffy.client.get_value',
    args: {
        'doctype': 'Sub Item',
        'filters': {'name': frm.doc.name},
        'fieldname': [
            'asset_name'
        ]
    },
    callback: function(r) {
        if (r.message.asset_name) {
            daffy.db.get_doc('Sub Item', frm.doc.name)
            .then(doc_ => {
                $.each(doc_.sub_item_details, function(i, item) {
                    items.push(item.item_name);
      
                });
        });
        
	    frm.set_query("sub_item", "asset_maintenance_tasks", function(doc, cdt, cdn) {
	    return{
		    filters: [
		    	['Item', 'item_code', 'in', items]
		    ]
	}
});
        }
        else{
             frm.set_query("sub_item", "asset_maintenance_tasks", function(doc, cdt, cdn) {
	    return{
		    filters: [
		    	['Item', 'item_code', 'in', items]
		    ]
	}
});
        }
    }
});

	}
})

cur_frm.add_fetch('sub_item','item_name','item_name');
