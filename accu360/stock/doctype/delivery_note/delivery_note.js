// Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

{% include 'accu360/selling/sales_common.js' %};

cur_frm.add_fetch('customer', 'tax_id', 'tax_id');

daffy.provide("accu360.stock");
daffy.provide("accu360.stock.delivery_note");

daffy.ui.form.on("Delivery Note", {
	setup: function(frm) {
		frm.custom_make_buttons = {
			'Packing Slip': 'Packing Slip',
			'Installation Note': 'Installation Note',
			'Sales Invoice': 'Invoice',
			'Stock Entry': 'Return',
		},
		frm.set_indicator_formatter('item_code',
			function(doc) {
				return (doc.docstatus==1 || doc.qty<=doc.actual_qty) ? "green" : "orange"
			})

		accu360.queries.setup_queries(frm, "Warehouse", function() {
			return accu360.queries.warehouse(frm.doc);
		});
		accu360.queries.setup_warehouse_query(frm);

		frm.set_query('project', function(doc) {
			return {
				query: "accu360.controllers.queries.get_project_name",
				filters: {
					'customer': doc.customer
				}
			}
		})

		frm.set_query('transporter', function() {
			return {
				filters: {
					'is_transporter': 1
				}
			}
		});

		frm.set_query('driver', function(doc) {
			return {
				filters: {
					'transporter': doc.transporter
				}
			}
		});


		frm.set_query('expense_account', 'items', function(doc, cdt, cdn) {
			if (accu360.is_perpetual_inventory_enabled(doc.company)) {
				return {
					filters: {
						"report_type": "Profit and Loss",
						"company": doc.company,
						"is_group": 0
					}
				}
			}
		});

		frm.set_query('cost_center', 'items', function(doc, cdt, cdn) {
			if (accu360.is_perpetual_inventory_enabled(doc.company)) {
				return {
					filters: {
						'company': doc.company,
						"is_group": 0
					}
				}
			}
		});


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

	onload: function(frm){
		
		// Issue in MRP cuz same timestamp - actual stock! 
		if(frm.doc.is_return) {
			frm.set_value("posting_time", daffy.datetime.now_time());
		}

		if(frm.doc.customer) {
			
					daffy.call({
						doc: frm.doc,
						method: "get_customer_contact",
						callback: function(r) {
							if(r.message){ this.frm.refresh_field("contact_number");}
					
						}
					});	
			}

		if(frm.doc.customer)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.stock.doctype.delivery_note.delivery_note.get_gst_state_number",
		args: {
		    'customer': frm.doc.customer_name
		},
		callback: function(r) {
		   if(r.message){
		       frm.set_value("customer_gst_state_code", r.message);
		       frm.refresh_field("");
		   }else{
		        // ----------- If Address Based on Customer Naming Series --------
			daffy.call({
			    method: "accu360.stock.doctype.delivery_note.delivery_note.get_gst_state_number",
			    args: {
			        'customer': frm.doc.customer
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

	print_without_amount: function(frm) {
		accu360.stock.delivery_note.set_print_hide(frm.doc);
	},

	validate: function(frm){
		if(!frm.doc.customer_gst_state_code){
			msgprint("Address needs to be set for Customer");
			daffy.validated=false;			
		}

	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && frm.doc.is_return === 1 && frm.doc.per_billed !== 100) {
			frm.add_custom_button(__('Credit Note'), function() {
				daffy.model.open_mapped_doc({
					method: "accu360.stock.doctype.delivery_note.delivery_note.make_sales_invoice",
					frm: cur_frm,
				})
			}, __('Create'));
			frm.page.set_inner_btn_group_as_primary(__('Create'));
		}
	}
});

cur_frm.add_fetch("item_tax_template","rate","tax_rate");

daffy.ui.form.on('Delivery Note', {
	customer: function(frm){
		
	  if(frm.doc.customer)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.stock.doctype.delivery_note.delivery_note.get_gst_state_number",
		args: {
		    'customer': frm.doc.customer_name
		},
		callback: function(r) {
		   if(r.message){
		       frm.set_value("customer_gst_state_code", r.message);
		       frm.refresh_field("");
		   }else{
		        // ----------- If Address Based on Customer Naming Series --------
			daffy.call({
			    method: "accu360.stock.doctype.delivery_note.delivery_note.get_gst_state_number",
			    args: {
			        'customer': frm.doc.customer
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
    }


});

daffy.ui.form.on('Delivery Note Item', {
    item_code(frm, cdt, cdn) {
        let row = daffy.get_doc(cdt, cdn);

		daffy.db.get_value('Item Price',  {item_code: row.item_code, price_list: frm.doc.selling_price_list}, 'price_list_rate')
    		.then(r => {
			if(r.message)
			{
				row.item_rate = r.message.price_list_rate;
				frm.refresh_field("items");
			}
    		});
    }
});

daffy.ui.form.on("Delivery Note Item", "item_rate", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", d.qty*d.rate);
    //frm.refresh_field("amount");
});
daffy.ui.form.on("Delivery Note Item", "discount", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    
});
daffy.ui.form.on("Delivery Note Item", "qty", (frm, cdt, cdn) => {
    if(frm.doc.is_pos!=1)
    {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    }
});

daffy.ui.form.on('Delivery Note', {
	customer: function(frm){
		
		if(frm.doc.customer)
		{
						
				daffy.call({
						doc: frm.doc,
						method: "get_customer_contact",
						callback: function(r) {
							if(r.message){ this.frm.refresh_field("contact_number");}
					
						}
					});	
			

	  }
    }


});

cur_frm.add_fetch('company_address',  'gst_state_number',  'company_gst_state_code');
cur_frm.add_fetch('shipping_address_name',  'gst_state_number',  'customer_gst_state_code');


daffy.ui.form.on('Delivery Note', {  
   company_address: function(frm) {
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
}
})

daffy.ui.form.on('Delivery Note', {  
   refresh: function(frm) {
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
}
})



daffy.ui.form.on('Delivery Note', {  
   company_address: function(frm) {
   if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
        frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
         var child = locals[cdt][cdn];
         return {
        filters: [
            ["is_inter_state", "=", 0],
            ["sales", "=", 1]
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
            ["sales", "=", 1]
        ]
    
    }
 }
    }
}
}
})

daffy.ui.form.on('Delivery Note', {  
   refresh: function(frm) {
   if(frm.doc.customer_gst_state_code && frm.doc.company_gst_state_code){
    if (frm.doc.customer_gst_state_code==frm.doc.company_gst_state_code) {
        frm.fields_dict['items'].grid.get_field('item_tax_template').get_query = function(doc, cdt, cdn) {
         var child = locals[cdt][cdn];
         return {
        filters: [
            ["is_inter_state", "=", 0],
            ["sales", "=", 1]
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
            ["sales", "=", 1]
        ]
    
    }
 }
    }
}
}
})

daffy.ui.form.on("Delivery Note Item", {
	expense_account: function(frm, dt, dn) {
		var d = locals[dt][dn];
		frm.update_in_all_rows('items', 'expense_account', d.expense_account);
	},
	cost_center: function(frm, dt, dn) {
		var d = locals[dt][dn];
		frm.update_in_all_rows('items', 'cost_center', d.cost_center);
	}
});

accu360.stock.DeliveryNoteController = accu360.selling.SellingController.extend({
	setup: function(doc) {
		this.setup_posting_date_time_check();
		this._super(doc);
		this.frm.make_methods = {
			'Delivery Trip': this.make_delivery_trip,
		};
	},
	refresh: function(doc, dt, dn) {
		var me = this;
		this._super();
		
		if ((!doc.is_return) && (doc.status!="Closed" || this.frm.is_new())) {
			if (this.frm.doc.docstatus===0) {
				this.frm.add_custom_button(__('Sales Order'),
					function() {
						if (!me.frm.doc.customer) {
							daffy.throw({
								title: __("Mandatory"),
								message: __("Please Select a Customer")
							});
						}
						accu360.utils.map_current_doc({
							method: "accu360.selling.doctype.sales_order.sales_order.make_delivery_note",
							source_doctype: "Sales Order",
							target: me.frm,
							setters: {
								customer: me.frm.doc.customer,
							},
							get_query_filters: {
								docstatus: 1,
								status: ["not in", ["Closed", "On Hold"]],
								per_delivered: ["<", 99.99],
								company: me.frm.doc.company,
								project: me.frm.doc.project || undefined,
							}
						})
					}, __("Get items from"));
			}
		}

		if (!doc.is_return && doc.status!="Closed") {
			if(flt(doc.per_installed, 2) < 100 && doc.docstatus==1)
				this.frm.add_custom_button(__('Installation Note'), function() {
					me.make_installation_note() }, __('Create'));

			if (doc.docstatus==1) {
				this.frm.add_custom_button(__('Sales Return'), function() {
					me.make_sales_return() }, __('Create'));
			}

			if (doc.docstatus==1) {
				this.frm.add_custom_button(__('Delivery Trip'), function() {
					me.make_delivery_trip() }, __('Create'));
			}

			if(doc.docstatus==0 && !doc.__islocal) {
				this.frm.add_custom_button(__('Packing Slip'), function() {
					daffy.model.open_mapped_doc({
						method: "accu360.stock.doctype.delivery_note.delivery_note.make_packing_slip",
						frm: me.frm
					}) }, __('Create'));
			}

			if (!doc.__islocal && doc.docstatus==1) {
				this.frm.page.set_inner_btn_group_as_primary(__('Create'));
			}
		}

		if (doc.docstatus==1) {
			this.show_stock_ledger();
			if (accu360.is_perpetual_inventory_enabled(doc.company)) {
				this.show_general_ledger();
			}
			if (this.frm.has_perm("submit") && doc.status !== "Closed") {
				me.frm.add_custom_button(__("Close"), function() { me.close_delivery_note() },
					__("Status"))
			}
		}

		if(doc.docstatus==1 && !doc.is_return && doc.status!="Closed" && flt(doc.per_billed) < 100) {
			// show Make Invoice button only if Delivery Note is not created from Sales Invoice
			var from_sales_invoice = false;
			from_sales_invoice = me.frm.doc.items.some(function(item) {
				return item.against_sales_invoice ? true : false;
			});

			if(!from_sales_invoice) {
				this.frm.add_custom_button(__('Sales Invoice'), function() { me.make_sales_invoice() },
					__('Create'));
			}
		}

		if(doc.docstatus==1 && doc.status === "Closed" && this.frm.has_perm("submit")) {
			this.frm.add_custom_button(__('Reopen'), function() { me.reopen_delivery_note() },
				__("Status"))
		}
		accu360.stock.delivery_note.set_print_hide(doc, dt, dn);

		if(doc.docstatus==1 && !doc.is_return && !doc.auto_repeat) {
			cur_frm.add_custom_button(__('Subscription'), function() {
				accu360.utils.make_subscription(doc.doctype, doc.name)
			}, __('Create'))
		}
	},

	make_sales_invoice: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.delivery_note.delivery_note.make_sales_invoice",
			frm: this.frm
		})
	},

	make_installation_note: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.delivery_note.delivery_note.make_installation_note",
			frm: this.frm
		});
	},

	make_sales_return: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.delivery_note.delivery_note.make_sales_return",
			frm: this.frm
		})
	},

	make_delivery_trip: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.stock.doctype.delivery_note.delivery_note.make_delivery_trip",
			frm: cur_frm
		})
	},

	tc_name: function() {
		this.get_terms();
	},

	items_on_form_rendered: function(doc, grid_row) {
		accu360.setup_serial_no();
	},

	packed_items_on_form_rendered: function(doc, grid_row) {
		accu360.setup_serial_no();
	},

	close_delivery_note: function(doc){
		this.update_status("Closed")
	},

	reopen_delivery_note : function() {
		this.update_status("Submitted")
	},

	update_status: function(status) {
		var me = this;
		daffy.ui.form.is_saving = true;
		daffy.call({
			method:"accu360.stock.doctype.delivery_note.delivery_note.update_delivery_note_status",
			args: {docname: me.frm.doc.name, status: status},
			callback: function(r){
				if(!r.exc)
					me.frm.reload_doc();
			},
			always: function(){
				daffy.ui.form.is_saving = false;
			}
		})
	},

	to_warehouse: function() {
		let packed_items_table = this.frm.doc["packed_items"];
		this.autofill_warehouse(this.frm.doc["items"], "target_warehouse", this.frm.doc.to_warehouse);
		if (packed_items_table && packed_items_table.length) {
			this.autofill_warehouse(packed_items_table, "target_warehouse", this.frm.doc.to_warehouse);
		}
	}

});

$.extend(cur_frm.cscript, new accu360.stock.DeliveryNoteController({frm: cur_frm}));

daffy.ui.form.on('Delivery Note', {
	setup: function(frm) {
		if(frm.doc.company) {
			frm.trigger("unhide_account_head");
		}
	},

	company: function(frm) {
		frm.trigger("unhide_account_head");
	},

	unhide_account_head: function(frm) {
		// unhide expense_account and cost_center if perpetual inventory is enabled in the company
		var aii_enabled = accu360.is_perpetual_inventory_enabled(frm.doc.company)
		frm.fields_dict["items"].grid.set_column_disp(["expense_account", "cost_center"], aii_enabled);
	}
})


accu360.stock.delivery_note.set_print_hide = function(doc, cdt, cdn){
	var dn_fields = daffy.meta.docfield_map['Delivery Note'];
	var dn_item_fields = daffy.meta.docfield_map['Delivery Note Item'];
	var dn_fields_copy = dn_fields;
	var dn_item_fields_copy = dn_item_fields;
	if (doc.print_without_amount) {
		dn_fields['currency'].print_hide = 1;
		dn_item_fields['rate'].print_hide = 1;
		dn_item_fields['discount_percentage'].print_hide = 1;
		dn_item_fields['price_list_rate'].print_hide = 1;
		dn_item_fields['amount'].print_hide = 1;
		dn_item_fields['discount_amount'].print_hide = 1;
		dn_fields['taxes'].print_hide = 1;
	} else {
		if (dn_fields_copy['currency'].print_hide != 1)
			dn_fields['currency'].print_hide = 0;
		if (dn_item_fields_copy['rate'].print_hide != 1)
			dn_item_fields['rate'].print_hide = 0;
		if (dn_item_fields_copy['amount'].print_hide != 1)
			dn_item_fields['amount'].print_hide = 0;
		if (dn_item_fields_copy['discount_amount'].print_hide != 1)
			dn_item_fields['discount_amount'].print_hide = 0;
		if (dn_fields_copy['taxes'].print_hide != 1)
			dn_fields['taxes'].print_hide = 0;
	}
}
