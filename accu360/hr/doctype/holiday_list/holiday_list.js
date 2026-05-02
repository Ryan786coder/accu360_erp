// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Holiday List', {
	refresh: function(frm) {
		if(!frm.is_new()) {
			frm.add_custom_button(__('Assign Holiday List'), function () {
				frm.trigger("assign_holiday_list");
			});
		}

		if (frm.doc.holidays) {
			frm.set_value('total_holidays', frm.doc.holidays.length);
		}
	},
	from_date: function(frm) {
		if (frm.doc.from_date && !frm.doc.to_date) {
			var a_year_from_start = daffy.datetime.add_months(frm.doc.from_date, 12);
			frm.set_value("to_date", daffy.datetime.add_days(a_year_from_start, -1));
		}
	},
	validate: function(frm) {
		var m = 0;
		const arr = [];
		var v = daffy.get_doc('Holiday List',frm.doc.name);
		for(var i=0; i<v.holidays.length-1;i++){
		    for (var j=i+1; j<v.holidays.length;j++){
		    if(v.holidays[i].holiday_date==v.holidays[j].holiday_date){
		       m=1;
		       arr.push(moment(v.holidays[j].holiday_date).format("DD-MM-YYYY"));
		    }
		  }
		}
		if(m==1){
			for(let i=0;i<arr.length;i++){
	    	 	msgprint("Duplicate Date: "+arr[i]);
	    	}
		     validated = false;
		}
	},
	
	assign_holiday_list: function(frm) {
		var d = new daffy.ui.Dialog({
			title: __('Assign Holiday List'),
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
    					indicator:'green'
				}, 5);

				daffy.call({
					doc: frm.doc,
					method: "assign_holiday_list",
					args: data,
					callback: function(r) {
						if(!r.exc) {
							d.hide();
							frm.reload_doc();
						}
						if(r.message){
							daffy.show_alert({
    								message:__('Holiday List assigned for ' + r.message + ' employees'),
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

daffy.ui.form.on('Holiday List',  'get_saturdays',  function(frm,cdt,cdn) {
    daffy.call({
    		method: "accu360.hr.doctype.holiday_list.holiday_list.get_saturdays",
    		args:{
    			starting_date: frm.doc.starting_date
    		},
    		callback: function(r) {
        		var d = locals[cdt][cdn];
        
        		for( var i=0;i<r.message.length;i++){
        			var row1 = frm.add_child("holidays");
        			row1.holiday_date = r.message[i];
       				row1.description = "Second & Fourth Saturday";
       				frm.refresh_field("holidays");
      			}	
        }
	})
});
