// Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

{% include 'accu360/public/js/controllers/buying.js' %};

daffy.provide("accu360.stock");

daffy.ui.form.on("Purchase Receipt", {
	setup: (frm) => {
		frm.make_methods = {
			'Landed Cost Voucher': () => {
				let lcv = daffy.model.get_new_doc('Landed Cost Voucher');
				lcv.company = frm.doc.company;

				let lcv_receipt = daffy.model.get_new_doc('Landed Cost Purchase Receipt');
				lcv_receipt.receipt_document_type = 'Purchase Receipt';
				lcv_receipt.receipt_document = frm.doc.name;
				lcv_receipt.supplier = frm.doc.supplier;
				lcv_receipt.grand_total = frm.doc.grand_total;
				lcv.purchase_receipts = [lcv_receipt];

				daffy.set_route("Form", lcv.doctype, lcv.name);
			},
		}
		
		frm.custom_make_buttons = {
			'Stock Entry': 'Return',
			'Purchase Invoice': 'Purchase Invoice'
		};

		frm.set_query("expense_account", "items", function() {
			return {
				query: "accu360.controllers.queries.get_expense_account",
				filters: {'company': frm.doc.company }
			}
		});
		
	},

	validate: function(frm){
		if(!frm.doc.customer_gst_state_code){
			msgprint("Address needs to be set for Supplier");
			daffy.validated=false;			
		}

	},

	naming_series: function(frm){
		frappe.call({
			method: "accu360.accounts.doctype.branch_settings.branch_settings.get_branch_name",
			args: {
			    'doctype': frm.doc.doctype,
			    'series': frm.doc.naming_series
			},
			callback: function(r) {
			   if(r.message){
				     frm.set_value("branch", r.message);
				     frm.refresh_fields();
				}
			}
		});
	},

	onload: function(frm) {
		accu360.queries.setup_queries(frm, "Warehouse", function() {
			return accu360.queries.warehouse(frm.doc);
		});

		 if(frm.doc.supplier && frm.doc.__islocal)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.get_gst_state_number",
		args: {
		    'supplier': frm.doc.supplier_name
		},
		callback: function(r) {
		   if(r.message){
		       frm.set_value("customer_gst_state_code", r.message);
		       frm.refresh_field("");
		   }else{
		        // ----------- If Address Based on Customer Naming Series --------
			daffy.call({
			    method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.get_gst_state_number",
			    args: {
			        'supplier': frm.doc.supplier
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }
		}
	   });

	}


	if(frm.doc.supplier && frm.doc.__islocal)
		{

			daffy.call({
						doc: frm.doc,
						method: "get_supplier_contact",
						callback: function(r) {
							if(r.message){ frm.refresh_field("contact_number");}
					
						}
					});	
			
		}
	},

	
	refresh: function(frm) {
		if(frm.doc.company) {
			frm.trigger("toggle_display_account_head");
		}

		if (frm.doc.docstatus === 1 && frm.doc.is_return === 1 && frm.doc.per_billed !== 100) {
			frm.add_custom_button(__('Debit Note'), function() {
				daffy.model.open_mapped_doc({
					method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.make_purchase_invoice",
					frm: cur_frm,
				})
			}, __('Create'));
			frm.page.set_inner_btn_group_as_primary(__('Create'));
		}


		if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    	if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
        	cur_frm.set_query("taxes_and_charges", function(doc, cdt, cdn) {
      		var d = locals[cdt][cdn];
      
       		return {
        		filters: [
            			["is_inter_state", "=", 0]
        			]
    
    			}
 			})
		}
 
    else{
        cur_frm.set_query("taxes_and_charges", function(doc, cdt, cdn) {
      	var d = locals[cdt][cdn];
      
       	return {
        filters: [
            ["is_inter_state", "=", 1]
        ]
    
    	}
 		})
    }
	}

	if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    	if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
        	frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
         	var child = locals[cdt][cdn];
         	return {
        	filters: [
            	["is_inter_state", "=", 0],
            	["purchase", "=", 1]
        	]
    
    	}
 	}
	}
 
    else{
       	frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
        var child = locals[cdt][cdn];
        return {
        filters: [
            ["is_inter_state", "=", 1],
            ["purchase", "=", 1]
        ]
    
    }
 	}
    }
	}
	},

	company: function(frm) {
		frm.trigger("toggle_display_account_head");
	},

	toggle_display_account_head: function(frm) {
		var enabled = accu360.is_perpetual_inventory_enabled(frm.doc.company)
		frm.fields_dict["items"].grid.set_column_disp(["cost_center"], enabled);
	},

	is_subcontracted: function(frm) {
		if (frm.doc.is_subcontracted === "Yes") {
			accu360.buying.get_default_bom(frm);
		}
		frm.toggle_reqd("supplier_warehouse", frm.doc.is_subcontracted==="Yes");
	},
	supplier: function(frm){
	  if(frm.doc.supplier)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.get_gst_state_number",
		args: {
		    'supplier': frm.doc.supplier_name
		},
		callback: function(r) {
		   if(r.message){
		       frm.set_value("customer_gst_state_code", r.message);	
		       frm.refresh_field("");
		       console.log("Field ",frm.doc.customer_gst_state_code);
		   }else{
		        // ----------- If Address Based on Customer Naming Series --------
			daffy.call({
			    method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.get_gst_state_number",
			    args: {
			        'supplier': frm.doc.supplier
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }
		}
	   });

	}


    },
    shipping_address: function(frm) {
  	 if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    	if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
       	 	cur_frm.set_query("taxes_and_charges", function(doc, cdt, cdn) {
      		var d = locals[cdt][cdn];
      
      		return {
        	filters: [
           	 	["is_inter_state", "=", 0]
        		]
    
    		}
 		})
		}	
 
    else{
        cur_frm.set_query("taxes_and_charges", function(doc, cdt, cdn) {
      	var d = locals[cdt][cdn];
      
       	return {
        filters: [
            ["is_inter_state", "=", 1]
        	]
    
    		}
	 	})
   		}
		}
	},
	company_address: function(frm) {
   	if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    	if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
        	frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
         	var child = locals[cdt][cdn];
         	return {
        	filters: [
            	["is_inter_state", "=", 0],
            	["purchase", "=", 1]
        		]
    
    		}
 		}
	}
 
    else{
      	frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
        var child = locals[cdt][cdn];
        return {
        filters: [
            ["is_inter_state", "=", 1],
            ["purchase", "=", 1]
        ]
    
    	}
 		}
    }
	}
	}
});

daffy.ui.form.on("Purchase Receipt", {
	supplier: function(frm) {
	if(frm.doc.supplier)
		{

			daffy.call({
						doc: frm.doc,
						method: "get_supplier_contact",
						callback: function(r) {
							if(r.message){ frm.refresh_field("contact_number");}
					
						}
					});	
			
		}
	},	

});

accu360.stock.PurchaseReceiptController = accu360.buying.BuyingController.extend({
	setup: function(doc) {
		this.setup_posting_date_time_check();
		this._super(doc);
	},
	refresh: function() {
		var me = this;
		this._super();
		
		if(this.frm.doc.docstatus===1) {
			this.show_stock_ledger();
			//removed for temporary
			this.show_general_ledger();

			this.frm.add_custom_button(__('Asset'), function() {
				daffy.route_options = {
					purchase_receipt: me.frm.doc.name,
				};
				daffy.set_route("List", "Asset");
			}, __("View"));

			this.frm.add_custom_button(__('Asset Movement'), function() {
				daffy.route_options = {
					reference_name: me.frm.doc.name,
				};
				daffy.set_route("List", "Asset Movement");
			}, __("View"));
		}

		if(!this.frm.doc.is_return && this.frm.doc.status!="Closed") {
			if (this.frm.doc.docstatus == 0) {
				this.frm.add_custom_button(__('Purchase Order'),
					function () {
						if (!me.frm.doc.supplier) {
							daffy.throw({
								title: __("Mandatory"),
								message: __("Please Select a Supplier")
							});
						}
						accu360.utils.map_current_doc({
							method: "accu360.buying.doctype.purchase_order.purchase_order.make_purchase_receipt",
							source_doctype: "Purchase Order",
							target: me.frm,
							setters: {
								supplier: me.frm.doc.supplier,
							},
							get_query_filters: {
								docstatus: 1,
								status: ["not in", ["Closed", "On Hold"]],
								per_received: ["<", 99.99],
								company: me.frm.doc.company
							}
						})
					}, __("Get items from"));
			}

			if(this.frm.doc.docstatus == 1 && this.frm.doc.status!="Closed") {
				if (this.frm.has_perm("submit")) {
					cur_frm.add_custom_button(__("Close"), this.close_purchase_receipt, __("Status"))
				}

				cur_frm.add_custom_button(__('Purchase Return'), this.make_purchase_return, __('Create'));

				cur_frm.add_custom_button(__('Make Stock Entry'), cur_frm.cscript['Make Stock Entry'], __('Create'));

				if(flt(this.frm.doc.per_billed) < 100) {
					cur_frm.add_custom_button(__('Purchase Invoice'), this.make_purchase_invoice, __('Create'));
				}
				cur_frm.add_custom_button(__('Retention Stock Entry'), this.make_retention_stock_entry, __('Create'));

				if(!this.frm.doc.auto_repeat) {
					cur_frm.add_custom_button(__('Subscription'), function() {
						accu360.utils.make_subscription(me.frm.doc.doctype, me.frm.doc.name)
					}, __('Create'))
				}

				cur_frm.page.set_inner_btn_group_as_primary(__('Create'));
			}
		}


		if(this.frm.doc.docstatus==1 && this.frm.doc.status === "Closed" && this.frm.has_perm("submit")) {
			cur_frm.add_custom_button(__('Reopen'), this.reopen_purchase_receipt, __("Status"))
		}

		this.frm.toggle_reqd("supplier_warehouse", this.frm.doc.is_subcontracted==="Yes");
	},

	make_purchase_invoice: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.make_purchase_invoice",
			frm: cur_frm
		})
	},

	make_purchase_return: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.make_purchase_return",
			frm: cur_frm
		})
	},

	close_purchase_receipt: function() {
		cur_frm.cscript.update_status("Closed");
	},

	reopen_purchase_receipt: function() {
		cur_frm.cscript.update_status("Submitted");
	},

	make_retention_stock_entry: function() {
		daffy.call({
			method: "accu360.stock.doctype.stock_entry.stock_entry.move_sample_to_retention_warehouse",
			args:{
				"company": cur_frm.doc.company,
				"items": cur_frm.doc.items
			},
			callback: function (r) {
				if (r.message) {
					var doc = daffy.model.sync(r.message)[0];
					daffy.set_route("Form", doc.doctype, doc.name);
				}
				else {
					daffy.msgprint(__("Purchase Receipt doesn't have any Item for which Retain Sample is enabled."));
				}
			}
		});
	},

});

// for backward compatibility: combine new and previous states
$.extend(cur_frm.cscript, new accu360.stock.PurchaseReceiptController({frm: cur_frm}));

cur_frm.cscript.update_status = function(status) {
	daffy.ui.form.is_saving = true;
	daffy.call({
		method:"accu360.stock.doctype.purchase_receipt.purchase_receipt.update_purchase_receipt_status",
		args: {docname: cur_frm.doc.name, status: status},
		callback: function(r){
			if(!r.exc)
				cur_frm.reload_doc();
		},
		always: function(){
			daffy.ui.form.is_saving = false;
		}
	})
}

cur_frm.fields_dict['items'].grid.get_field('project').get_query = function(doc, cdt, cdn) {
	return {
		filters: [
			['Project', 'status', 'not in', 'Completed, Cancelled']
		]
	}
}

cur_frm.cscript.select_print_heading = function(doc, cdt, cdn) {
	if(doc.select_print_heading)
		cur_frm.pformat.print_heading = doc.select_print_heading;
	else
		cur_frm.pformat.print_heading = "Purchase Receipt";
}

cur_frm.fields_dict['select_print_heading'].get_query = function(doc, cdt, cdn) {
	return {
		filters: [
			['Print Heading', 'docstatus', '!=', '2']
		]
	}
}

cur_frm.fields_dict['items'].grid.get_field('bom').get_query = function(doc, cdt, cdn) {
	var d = locals[cdt][cdn]
	return {
		filters: [
			['BOM', 'item', '=', d.item_code],
			['BOM', 'is_active', '=', '1'],
			['BOM', 'docstatus', '=', '1']
		]
	}
}

daffy.provide("accu360.buying");


daffy.ui.form.on('Purchase Receipt Item', {
    item_code(frm, cdt, cdn) {
        let row = daffy.get_doc(cdt, cdn);

		daffy.db.get_value('Item Price',  {item_code: row.item_code, price_list: frm.doc.buying_price_list}, 'price_list_rate')
    		.then(r => {
			if(r.message)
			{
				row.item_rate = r.message.price_list_rate;
				frm.refresh_field("items");
			}
    		});

    	var d = locals[cdt][cdn];
    	daffy.model.set_value(cdt, cdn,"project", frm.doc.project);
    	frm.refresh_field("items");

    	var d = locals[cdt][cdn];
		daffy.db.get_value('Item', {name: d.item_code}, 'sample_quantity', (r) => {
			daffy.model.set_value(cdt, cdn, "sample_quantity", r.sample_quantity);
			validate_sample_quantity(frm, cdt, cdn);
		});


    },
    item_rate(frm, cdt, cdn) {
    	var d = locals[cdt][cdn];
   		daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    	frm.refresh_field("rate");
    	//daffy.model.set_value(cdt, cdn,"amount", d.qty*d.rate);
    	//frm.refresh_field("amount");
    },
    discount(frm, cdt, cdn) {
    	var d = locals[cdt][cdn];
    	daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    	frm.refresh_field("rate");
    	daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    	frm.refresh_field("rate");
    	//daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    	//frm.refresh_field("amount");
    },
    qty(frm, cdt, cdn) {
    	var d = locals[cdt][cdn];
    	daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    	frm.refresh_field("rate");
    	daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    	frm.refresh_field("rate");
    	//daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    	//frm.refresh_field("amount");

    	validate_sample_quantity(frm, cdt, cdn);
    },
	sample_quantity: function(frm, cdt, cdn) {
		validate_sample_quantity(frm, cdt, cdn);
	},
	batch_no: function(frm, cdt, cdn) {
		validate_sample_quantity(frm, cdt, cdn);
	}


});


cur_frm.add_fetch('shipping_address',  'gst_state_number',  'company_gst_state_code');
cur_frm.add_fetch('supplier_address',  'gst_state_number',  'customer_gst_state_code');


cur_frm.cscript['Make Stock Entry'] = function() {
	daffy.model.open_mapped_doc({
		method: "accu360.stock.doctype.purchase_receipt.purchase_receipt.make_stock_entry",
		frm: cur_frm,
	})
}

var validate_sample_quantity = function(frm, cdt, cdn) {
	var d = locals[cdt][cdn];
	if (d.sample_quantity && d.qty) {
		daffy.call({
			method: 'accu360.stock.doctype.stock_entry.stock_entry.validate_sample_quantity',
			args: {
				batch_no: d.batch_no,
				item_code: d.item_code,
				sample_quantity: d.sample_quantity,
				qty: d.qty
			},
			callback: (r) => {
				daffy.model.set_value(cdt, cdn, "sample_quantity", r.message);
			}
		});
	}
};
