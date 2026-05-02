// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Assets Check Up For Maintenance', {
	 refresh: function(frm) {
		
		// Hiding plus buttons from document links, dashboard
		$(".btn-new").hide();


	 	if(frm.doc.docstatus==1 && frm.doc.repair_required==1){
	 	frm.add_custom_button(__("Create Asset Repair"), function() {
	 		frm.trigger("create_asset_repair");
	 	}).addClass("btn-primary");
	    }

	    if(!frm.doc.__islocal && frm.doc.sub_item_for_maintenance!=""){
	    	frm.toggle_display('fetch_sub_item', false);
	    }
	    if(frm.doc.sub_item_for_maintenance==""){
	    	frm.toggle_display('fetch_sub_item', true);
	    }

	 },
	 create_asset_repair: function(frm) {
		daffy.call({
			args: {
				"asset": frm.doc.asset_name,
				"asset_name": frm.doc.asset_description,
				"item_code": frm.doc.item_name,
				"check_up_ref": frm.doc.name,
				"repair_required": frm.doc.repair_required
			},
			method: "accu360.assets.doctype.assets_check_up_for_maintenance.assets_check_up_for_maintenance.create_asset_repair",
			callback: function(r) {
				var doclist = daffy.model.sync(r.message);
				daffy.set_route("Form", doclist[0].doctype, doclist[0].name);
			}
		})
	},
	});

cur_frm.add_fetch('asset_name',  'asset_name',  'asset_description');
cur_frm.add_fetch('asset_name',  'serial_no',  'serial_no');
cur_frm.add_fetch('asset_name',  'item_code',  'item_name');

daffy.ui.form.on("Assets Check Up For Maintenance","fetch_sub_item",function(frm){
        	if(frm.doc.asset_name){
        		return daffy.call({
        			doc: frm.doc,
        			method: "get_sub_item",
        			args:{
        				"doc":frm.doc.asset_name
        			},
        			callback: function(r) {
        			if(frm.doc.sub_item_for_maintenance){
        				frm.doc.sub_item_for_maintenance = ""
        				refresh_field("sub_item_for_maintenance")
        			}
        			$.each(r.message, function(i, d) {
        				var row = frm.add_child("sub_item_for_maintenance");
        				row.sub_item = d.item_name;
        				row.item_description = d.item_description;
        				row.position = d.position;
        				refresh_field("sub_item_for_maintenance");
        				});	
        			}
        		})
        	}
        });

