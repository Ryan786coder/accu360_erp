// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Asset Maintenance Log', {
	asset_maintenance: (frm) => {
		frm.set_query('task', function(doc) {
			return {
				query: "accu360.assets.doctype.asset_maintenance_log.asset_maintenance_log.get_maintenance_tasks",
				filters: {
					'asset_maintenance': doc.asset_maintenance
				}
			};
		});
	},

	refresh: function(frm){

		// Hiding plus buttons from document links, dashboard
		$(".btn-new").hide();


	 	if(frm.doc.docstatus==0 && !frm.doc.__islocal){
	 	frm.add_custom_button(__("Create Gate Pass"), function() {
	 		frm.trigger("create_gate_pass");
	 	}).addClass("btn-primary");
	    }
		
		if(!frm.doc.__islocal && frm.doc.docstatus==0 && frm.doc.source == "Internal"){
		 frm.add_custom_button(__("Material Request"), function() {
			if(frm.is_dirty()){
				daffy.throw("Unsaved elements found, kindly save !")
			}
			frm.call({
				doc: frm.doc,
				method: "create_material_request",
				callback: function(r) {
				}
			});
		 }).addClass("btn-primary");
		}
		else if(!frm.doc.__islocal && frm.doc.docstatus==0 && frm.doc.source == "External"){
		 frm.add_custom_button(__("Purchase Order"), function() {
			frm.call({
				doc: frm.doc,
				method: "create_purchase_order",
				callback: function(r) {
					daffy.set_route('Form', 'Purchase Order', r.message);
					
				}
			});
			
		 }).addClass("btn-primary");
		}

		if(!frm.doc.__islocal && frm.doc.sub_item_for_maintenance!=""){
	    	frm.toggle_display('fetch_sub_item', false);
	    }
	    if(frm.doc.sub_item_for_maintenance==""){
	    	frm.toggle_display('fetch_sub_item', true);
	    }



	// Refresh End
	},
	create_gate_pass: function(frm) {
		daffy.call({
			args: {
				"asset_maintenance_log_ref": frm.doc.name
			},
			method: "accu360.assets.doctype.asset_maintenance_log.asset_maintenance_log.create_gate_pass",
			callback: function(r) {
				var doclist = daffy.model.sync(r.message);
				daffy.set_route("Form", doclist[0].doctype, doclist[0].name);
			}
		})
	}

	
});

daffy.ui.form.on("Asset Maintenance Log Item", "item_code", (frm, cdt, cdn) => {
	var d = locals[cdt][cdn];
	if(d.item_code){
		daffy.db.get_doc('Item', d.item_code)
    		  .then(doc => {
        		daffy.model.set_value(cdt, cdn,"item_name", doc.item_name);
			daffy.model.set_value(cdt, cdn,"description", doc.description);
			daffy.model.set_value(cdt, cdn,"uom", doc.stock_uom);
			daffy.model.set_value(cdt, cdn,"conversion_factor", 1);
			daffy.model.set_value(cdt, cdn,"warehouse", frm.doc.warehouse);
     		});
		frm.refresh_field("log_items");
	}
});



daffy.ui.form.on("Asset Maintenance Log","fetch_sub_item",function(frm){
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

daffy.ui.form.on("Asset Maintenance Log", "completion_date", (frm, cdt, cdn) => {
   $.each(frm.doc.sub_item_for_maintenance || [], function(i, d) {
       d.last_checked = frm.doc.completion_date;
});
refresh_field("sub_item_for_maintenance");
});



