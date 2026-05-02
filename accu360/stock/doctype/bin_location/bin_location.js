// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Bin Location', {
	 validate: function(frm) {
	 	let a = frm.doc.zone+'-'+frm.doc.aisle+'-'+frm.doc.rack+'-'+frm.doc.self_1+'-'+frm.doc.bin;
	 	if(frm.doc.warehouse){
	 		frm.set_value("bin_location",a);
	 		frm.refresh_field("bin_location");
	 	}


	 },
	 refresh: function(frm) {
	 	frm.set_df_property("warehouse", "read_only", frm.is_new() ? 0 : 1);
	 	frm.set_df_property("zone", "read_only", frm.is_new() ? 0 : 1);
	 	frm.set_df_property("aisle", "read_only", frm.is_new() ? 0 : 1);
	 	frm.set_df_property("rack", "read_only", frm.is_new() ? 0 : 1);
	 	frm.set_df_property("self_1", "read_only", frm.is_new() ? 0 : 1);
	 	frm.set_df_property("bin", "read_only", frm.is_new() ? 0 : 1);
	 	
	 },
	 generate_barcode: function(frm) {
	 	let a = frm.doc.zone+'-'+frm.doc.aisle+'-'+frm.doc.rack+'-'+frm.doc.self_1+'-'+frm.doc.bin;
	 	if(frm.doc.warehouse){
	 		frm.set_value("barcode_1",a);
	 		frm.refresh_field("barcode_1");
	 	}

	 },
	 available_for_selling: function(frm) {
	 	frm.set_value('available_for_storage',0);
	 	frm.refresh_field('available_for_storage');
	 },
	 available_for_replenish: function(frm) {
	 	frm.set_value('available_for_storage',0);
	 	frm.refresh_field('available_for_storage');
	 },
	 available_for_storage: function(frm) {
	 	frm.set_value('available_for_selling',0);
	 	frm.refresh_field('available_for_selling');
	 	frm.set_value('available_for_replenish',0);
	 	frm.refresh_field('available_for_replenish');
	 }
});

cur_frm.add_fetch('warehouse','warehouse_name','warehouse_name');


