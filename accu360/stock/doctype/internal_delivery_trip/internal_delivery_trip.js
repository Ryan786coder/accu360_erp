// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Internal Delivery Trip', {
	 before_submit: function(frm) {
	 	 daffy.call({
					method: "accu360.stock.doctype.internal_delivery_trip.internal_delivery_trip.check_multi_trip",
					args: {"d_name": cur_frm.doc.name},
				callback: function(r) {
					
					 if(r.message){
					 	msgprint("Trips not fully completed.");
		    			daffy.validated = false;
					 }
					 else if(frm.doc.total_trips!=frm.doc.multi_trips.length){
		    			msgprint("Number of Trips is not equal to Total Trips.");
		    			daffy.validated = false;
					}else{
						frm.set_value("start_flag",2);
	 					frm.refresh_field("start_flag");

	 					frm.set_value("trip_status","Completed");
	 					frm.refresh_field("trip_status");
						frm.save('Submit');
					}
					}
				});	

	 },
	 validate: function(frm) {

	 	if(frm.doc.__islocal){
	 		frm.set_value("trip_status","Pending");
	 		frm.refresh_field("trip_status");
	 	}
	 },
	 refresh: function(frm) {

	    if(frm.doc.trip_status=="Pending" && !frm.doc.__islocal){

	 		frm.add_custom_button(__("Schedule"), function() {
	 			frm.set_value("trip_status","In Schedule");
	 			frm.refresh_field("trip_status");
	 			frm.save();
	 		});
	 	}else if(frm.doc.trip_status=="In Schedule"){

	 		frm.add_custom_button(__("In Transit"), function() {
	 			frm.set_value("trip_status","In Transit");
	 			frm.refresh_field("trip_status");

	 			frm.set_value("start_flag",1);
	 			frm.refresh_field("start_flag");
	 			frm.save();
	 		});
	 	}else{

	 	}




	 	if(frm.doc.stock_entry_ref && !frm.doc.source_address_link && !frm.doc.target_address_link){

	 		daffy.call({
   				method: 'daffy.client.get_value',
    			args: {
        			'doctype': 'Stock Entry',
        			'filters': {'name': frm.doc.stock_entry_ref},
        			'fieldname': [
            			'source_warehouse_address',
            			'source_address_display',
            			'destination_address',
            			'destination_address_display'
        			]
    			},
    			callback: function(r) {
        			if (r.message) {
            			frm.set_value("source_address_link",r.message.source_warehouse_address);
            			frm.refresh_field("source_address_link");
            			frm.set_value("source_address_display",r.message.source_address_display);
            			frm.refresh_field("source_address_display");
            			frm.set_value("target_address_link",r.message.destination_address);
            			frm.refresh_field("target_address_link");
            			frm.set_value("target_address_display",r.message.destination_address_display);
            			frm.refresh_field("target_address_display");
        			}
    			}
			});

	 	}
	

	 	frm.set_df_property("total_trips", "read_only", frm.doc.start_flag);

	 	

	 }
});

daffy.ui.form.on('Multi Trips', {
	load_in: function (frm, cdt, cdn) {
		var row = locals[cdt][cdn];
			if(row.load_in=="1"){
				daffy.model.set_value(cdt, cdn, "load_in_time", daffy.datetime.now_datetime());
			}
			else{
				daffy.model.set_value(cdt, cdn, "load_in_time", "");
			}
		},
	load_out: function (frm, cdt, cdn) {
		var row = locals[cdt][cdn];
			if(row.load_out=="1"){
				daffy.model.set_value(cdt, cdn, "load_out_time", daffy.datetime.now_datetime());
			}
			else{
				daffy.model.set_value(cdt, cdn, "load_out_time", "");
			}
		}
});
