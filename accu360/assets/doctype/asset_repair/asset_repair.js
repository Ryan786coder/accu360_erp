// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Asset Repair', {

	validate: (frm) =>{
		if(!frm.doc.cancel_reason && frm.doc.repair_status == "Cancelled"){
			daffy.throw(__('Cancellation reason is required'));
			daffy.validated = false;
		}
	},

	repair_status: (frm) => {
		if (frm.doc.completion_date && frm.doc.repair_status == "Completed") {
			daffy.call ({
				method: "accu360.assets.doctype.asset_repair.asset_repair.get_downtime",
				args: {
					"failure_date":frm.doc.failure_date,
					"completion_date":frm.doc.completion_date
				},
				callback: function(r) {
					if(r.message) {
						frm.set_value("downtime", r.message + " Hrs");
					}
				}
			});
		}

		if(!frm.doc.cancel_reason && frm.doc.repair_status == "Cancelled"){
			let d = new daffy.ui.Dialog({
    			title: 'Cancellation Reason',
    			fields: [{
            			label: 'Cancellation Reason',
            			fieldname: 'cancel_reason',
            			fieldtype: 'Small Text',
				reqd: 1
        		}],
    			primary_action_label: 'Save',
    			primary_action(values) {
        			console.log(values.cancel_reason);
        			frm.set_value("cancel_reason", values.cancel_reason);
				frm.refresh();

				d.hide();
    			}
			});

			d.show();
		}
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

		if(frm.doc.asset_check_up_ref){
			frm.toggle_display('fetch_sub_item', false);
		}

		if(!frm.doc.__islocal && frm.doc.asset_repair_sub_item!=""){
	    	frm.toggle_display('fetch_sub_item', false);
	    }

	// Refresh End
	},
	create_gate_pass: function(frm) {
		daffy.call({
			args: {
				"asset_repair_ref": frm.doc.name
			},
			method: "accu360.assets.doctype.asset_repair.asset_repair.create_gate_pass",
			callback: function(r) {
				var doclist = daffy.model.sync(r.message);
				daffy.set_route("Form", doclist[0].doctype, doclist[0].name);
			}
		})
	}
});

daffy.ui.form.on("Asset Repair Item", "item_code", (frm, cdt, cdn) => {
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

daffy.ui.form.on("Asset Repair","fetch_sub_item",function(frm){
        	if(frm.doc.asset_name){
        		return daffy.call({
        			doc: frm.doc,
        			method: "get_sub_item",
        			args:{
        				"doc":frm.doc.asset_name
        			},
        			callback: function(r) {
        			if(frm.doc.asset_repair_sub_item){
        				frm.doc.asset_repair_sub_item = ""
        				refresh_field("asset_repair_sub_item")
        			}
        			$.each(r.message, function(i, d) {
        				var row = frm.add_child("asset_repair_sub_item");
        				row.sub_item = d.item_name;
        				row.item_description = d.item_description;
        				row.position = d.position;
        				refresh_field("asset_repair_sub_item");
        				});	
        			}
        		})
        	}
        });

daffy.ui.form.on("Asset Repair","refresh",function(frm){
        	if(frm.doc.asset_name && frm.doc.repair_required){
        		return daffy.call({
        			doc: frm.doc,
        			method: "get_sub_item_check_up",
        			args:{
        				"doc":frm.doc.asset_check_up_ref
        			},
        			callback: function(r) {
        			if(frm.doc.asset_repair_sub_item){
        				frm.doc.asset_repair_sub_item = ""
        				refresh_field("asset_repair_sub_item")
        			}
        			$.each(r.message, function(i, d) {
        				var row = frm.add_child("asset_repair_sub_item");
        				row.sub_item = d.sub_item;
        				row.item_description = d.item_description;
        				row.position = d.position;
        				row.remarks = d.repair_description
        				refresh_field("asset_repair_sub_item");
        				});	
        			}
        		})
        	}
        });

daffy.ui.form.on("Asset Repair", "completion_date", (frm, cdt, cdn) => {
   $.each(frm.doc.asset_repair_sub_item || [], function(i, d) {
       d.last_checked = frm.doc.completion_date;
});
refresh_field("asset_repair_sub_item");
});
