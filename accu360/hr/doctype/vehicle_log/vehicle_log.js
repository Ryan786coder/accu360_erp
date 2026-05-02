// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on("Vehicle Log", {
	refresh: function(frm) {
		if(frm.doc.docstatus == 1) {
			frm.add_custom_button(__('Expense Claim'), function() {
				frm.events.expense_claim(frm);
			}, __('Create'));
			frm.page.set_inner_btn_group_as_primary(__('Create'));
		}

		if(frm.doc.internal_delivery_trip_ref) {
			 let vehicles =[];

        	daffy.call({
    		method: 'daffy.client.get_value',
    			args: {
        		'doctype': 'Internal Delivery Trip',
        		'filters': {'name': frm.doc.internal_delivery_trip_ref},
        		'fieldname': [
            	'name'
        		]
    		},
    		callback: function(r) {
        	if (r.message.name) {
            		daffy.db.get_doc('Internal Delivery Trip', frm.doc.internal_delivery_trip_ref)
            			.then(doc_ => {
                			$.each(doc_.multi_trips, function(i, item) {
                    				vehicles.push(item.vehicle);
                			});
       		 	});
        
	    		frm.set_query("license_plate", function() {
				return {
					filters: [
						["Vehicle","name", "in", vehicles]
					]
				}
			});
        	 }
    	       }
	    });
	  }
	},

	validate: function(frm){
		frm.trigger("fetch_details");
	},

	license_plate: function(frm){
		frm.trigger("fetch_details");
	},

	fetch_details: function(frm){
		if(frm.doc.license_plate)
		{
			daffy.db.get_value('Vehicle', frm.doc.license_plate, 'consumption_type')
	    			.then(r => {
					frm.set_value("consumption_type", r.message.consumption_type);
					frm.refresh_fields();	
	    		});
			daffy.db.get_value('Vehicle', frm.doc.license_plate, 'last_odometer')
	    			.then(r => {
					frm.set_value("last_odometer", r.message.last_odometer);
					frm.refresh_fields();		
	    		});
		}
	},

	expense_claim: function(frm){
		daffy.call({
			method: "accu360.hr.doctype.vehicle_log.vehicle_log.make_expense_claim",
			args:{
				docname: frm.doc.name
			},
			callback: function(r){
				var doc = daffy.model.sync(r.message);
				daffy.set_route('Form', 'Expense Claim', r.message.name);
			}
		});
	}
});

cur_frm.add_fetch('license_plate', 'consumed_per_km', 'consumed_per_km');
cur_frm.add_fetch('license_plate', 'consumed_per_hour', 'consumed_per_hour');
