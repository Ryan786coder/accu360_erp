// Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

{% include 'accu360/selling/sales_common.js' %}

daffy.ui.form.on("Sales Order", {
	setup: function(frm) {
		frm.custom_make_buttons = {
			'Delivery Note': 'Delivery Note',
			'Pick List': 'Pick List',
			'Sales Invoice': 'Sales Invoice',
			'Material Request': 'Material Request',
			'Purchase Order': 'Purchase Order',
			'Project': 'Project',
			'Payment Entry': "Payment",
			'Work Order': "Work Order"
		}
		frm.add_fetch('customer', 'tax_id', 'tax_id');

		// formatter for material request item
		frm.set_indicator_formatter('item_code',
			function(doc) { return (doc.stock_qty<=doc.delivered_qty) ? "green" : "orange" })

		frm.set_query('company_address', function(doc) {
			if(!doc.company) {
				daffy.throw(__('Please set Company'));
			}

			return {
				query: 'daffy.contacts.doctype.address.address.address_query',
				filters: {
					link_doctype: 'Company',
					link_name: doc.company
				}
			};
		})
	},
	refresh: function(frm) {
		
		if(frm.doc.docstatus === 1 && frm.doc.status !== 'Closed'
			&& flt(frm.doc.per_delivered, 6) < 100 && flt(frm.doc.per_billed, 6) < 100) {
			frm.add_custom_button(__('Update Items'), () => {
				accu360.utils.update_child_items({
					frm: frm,
					child_docname: "items",
					child_doctype: "Sales Order Detail",
					cannot_add_row: false,
				})
			});
		}
	},

	naming_series: function(frm){
		daffy.call({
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
		if (!frm.doc.transaction_date){
			frm.set_value('transaction_date', daffy.datetime.get_today())
		}
		accu360.queries.setup_queries(frm, "Warehouse", function() {
			return accu360.queries.warehouse(frm.doc);
		});

		frm.set_query('project', function(doc, cdt, cdn) {
			return {
				query: "accu360.controllers.queries.get_project_name",
				filters: {
					'customer': doc.customer
				}
			}
		});

		accu360.queries.setup_warehouse_query(frm);

		if(frm.doc.customer && frm.doc.company_address)
		{
				daffy.call({
					doc: frm.doc,
					method: "get_customer_contact",
					callback: function(r) {
						if(r.message){ 
							this.frm.refresh_field("contact_number");
						}

						daffy.call({
			method: "accu360.selling.doctype.sales_order.sales_order.get_gst_state_number_co",
			args: {
			    'company_address': frm.doc.company_address
			},
			callback: function(r) {
			   if(r.message){
				    frm.set_value("company_gst_state_code", r.message);
				    frm.refresh_field("");
				}
			}
			});
					
					}

				});


	  }

	  if(frm.doc.customer)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.selling.doctype.sales_order.sales_order.get_gst_state_number",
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
			    method: "accu360.selling.doctype.sales_order.sales_order.get_gst_state_number",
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


	customer: function(frm)
	{

		if(frm.doc.customer) {
			daffy.call({
				"method": "accu360.accounts.utils.get_balance_on",
				"args": {
					"date": frm.doc.posting_date, 
					"party_type": 'Customer', 
					"party": frm.doc.customer
				},
				callback: function(r) {
					if(r.message) {
						frm.set_value('customer_ledger_balance', format_currency(r.message, accu360.get_currency(frm.doc.company)));
						frm.refresh_field('customer_ledger_balance', 'accounts');
						

					}
					
			}

			
	    	});
	
			

			
	  }
	},


	validate: function(frm){
		if(!frm.doc.customer_gst_state_code){
			msgprint("Address needs to be set for Customer");
			daffy.validated=false;			
		}

	},

	delivery_date: function(frm) {
		$.each(frm.doc.items || [], function(i, d) {
			if(!d.delivery_date) d.delivery_date = frm.doc.delivery_date;
		});
		refresh_field("items");
	}
});

cur_frm.add_fetch("item_tax_template","rate","tax_rate");

daffy.ui.form.on('Sales Order', {
	customer: function(frm){
		
	  if(frm.doc.customer)
	  {
	   // ----------- If Address Based on Customer Name --------
	   daffy.call({
		method: "accu360.selling.doctype.sales_order.sales_order.get_gst_state_number",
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
			    method: "accu360.selling.doctype.sales_order.sales_order.get_gst_state_number",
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

daffy.ui.form.on('Sales Order Item', {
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

daffy.ui.form.on("Sales Order Item", "item_rate", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", d.qty*d.rate);
    //frm.refresh_field("amount");
});
daffy.ui.form.on("Sales Order Item", "discount", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    
});
daffy.ui.form.on("Sales Order Item", "qty", (frm, cdt, cdn) => {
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

daffy.ui.form.on('Sales Order', {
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
cur_frm.add_fetch('customer_address',  'gst_state_number',  'customer_gst_state_code');


daffy.ui.form.on('Sales Order', {  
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

daffy.ui.form.on('Sales Order', {  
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


daffy.ui.form.on('Sales Order', {  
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

daffy.ui.form.on('Sales Order', {  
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




daffy.ui.form.on("Sales Order Item", {
	item_code: function(frm,cdt,cdn) {
		var row = locals[cdt][cdn];
		if (frm.doc.delivery_date) {
			row.delivery_date = frm.doc.delivery_date;
			refresh_field("delivery_date", cdn, "items");
		} else {
			frm.script_manager.copy_from_first_row("items", row, ["delivery_date"]);
		}
	},
	delivery_date: function(frm, cdt, cdn) {
		if(!frm.doc.delivery_date) {
			accu360.utils.copy_value_in_all_rows(frm.doc, cdt, cdn, "items", "delivery_date");
		}
	}
});

accu360.selling.SalesOrderController = accu360.selling.SellingController.extend({
	onload: function(doc, dt, dn) {
		this._super();
	},

	refresh: function(doc, dt, dn) {
		var me = this;
		this._super();
		let allow_delivery = false;

		

		if (doc.docstatus==1) {

			if(this.frm.has_perm("submit")) {
				if(doc.status === 'On Hold') {
				   // un-hold
				   this.frm.add_custom_button(__('Resume'), function() {
					   me.frm.cscript.update_status('Resume', 'Draft')
				   }, __("Status"));

				   if(flt(doc.per_delivered, 6) < 100 || flt(doc.per_billed) < 100) {
					   // close
					   this.frm.add_custom_button(__('Close'), () => this.close_sales_order(), __("Status"))
				   }
				}
			   	else if(doc.status === 'Closed') {
				   // un-close
				   this.frm.add_custom_button(__('Re-open'), function() {
					   me.frm.cscript.update_status('Re-open', 'Draft')
				   }, __("Status"));
			   }
			}
			if(doc.status !== 'Closed') {
				if(doc.status !== 'On Hold') {
					allow_delivery = this.frm.doc.items.some(item => item.delivered_by_supplier === 0 && item.qty > flt(item.delivered_qty))
						&& !this.frm.doc.skip_delivery_note

					if (this.frm.has_perm("submit")) {
						if(flt(doc.per_delivered, 6) < 100 || flt(doc.per_billed) < 100) {
							// hold
							this.frm.add_custom_button(__('Hold'), () => this.hold_sales_order(), __("Status"))
							// close
							this.frm.add_custom_button(__('Close'), () => this.close_sales_order(), __("Status"))
						}
					}

					this.frm.add_custom_button(__('Pick List'), () => this.create_pick_list(), __('Create'));

					// delivery note
					if(flt(doc.per_delivered, 6) < 100 && ["Sales", "Shopping Cart"].indexOf(doc.order_type)!==-1 && allow_delivery) {
						this.frm.add_custom_button(__('Delivery Note'), () => this.make_delivery_note_based_on_delivery_date(), __('Create'));
						this.frm.add_custom_button(__('Work Order'), () => this.make_work_order(), __('Create'));
					}

					// sales invoice
					if(flt(doc.per_billed, 6) < 100) {
						this.frm.add_custom_button(__('Sales Invoice'), () => me.make_sales_invoice(), __('Create'));
					}

					// material request
					if(!doc.order_type || ["Sales", "Shopping Cart"].indexOf(doc.order_type)!==-1
						&& flt(doc.per_delivered, 6) < 100) {
						this.frm.add_custom_button(__('Material Request'), () => this.make_material_request(), __('Create'));
						this.frm.add_custom_button(__('Request for Raw Materials'), () => this.make_raw_material_request(), __('Create'));
					}

					// make purchase order
						this.frm.add_custom_button(__('Purchase Order'), () => this.make_purchase_order(), __('Create'));

					// maintenance
					if(flt(doc.per_delivered, 2) < 100 &&
							["Sales", "Shopping Cart"].indexOf(doc.order_type)===-1) {
						this.frm.add_custom_button(__('Maintenance Visit'), () => this.make_maintenance_visit(), __('Create'));
						this.frm.add_custom_button(__('Maintenance Schedule'), () => this.make_maintenance_schedule(), __('Create'));
					}

					// project
					if(flt(doc.per_delivered, 2) < 100) {
							this.frm.add_custom_button(__('Project'), () => this.make_project(), __('Create'));
					}

					if(!doc.auto_repeat) {
						this.frm.add_custom_button(__('Subscription'), function() {
							accu360.utils.make_subscription(doc.doctype, doc.name)
						}, __('Create'))
					}

					if (doc.docstatus === 1 && !doc.inter_company_order_reference) {
						let me = this;
						daffy.model.with_doc("Customer", me.frm.doc.customer, () => {
							let customer = daffy.model.get_doc("Customer", me.frm.doc.customer);
							let internal = customer.is_internal_customer;
							let disabled = customer.disabled;
							if (internal === 1 && disabled === 0) {
								me.frm.add_custom_button("Inter Company Order", function() {
									me.make_inter_company_order();
								}, __('Create'));
							}
						});
					}
				}
				// payment request
				if(flt(doc.per_billed)<100) {
					this.frm.add_custom_button(__('Payment Request'), () => this.make_payment_request(), __('Create'));
					this.frm.add_custom_button(__('Payment'), () => this.make_payment_entry(), __('Create'));
				}
				this.frm.page.set_inner_btn_group_as_primary(__('Create'));
			}
		}

		if (this.frm.doc.docstatus===0) {
			this.frm.add_custom_button(__('Quotation'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.selling.doctype.quotation.quotation.make_sales_order",
						source_doctype: "Quotation",
						target: me.frm,
						setters: [
							{
								label: "Customer",
								fieldname: "party_name",
								fieldtype: "Link",
								options: "Customer",
								default: me.frm.doc.customer || undefined
							}
						],
						get_query_filters: {
							company: me.frm.doc.company,
							docstatus: 1,
							status: ["!=", "Lost"]
						}
					})
				}, __("Get items from"));
		}

		this.order_type(doc);
	},

	create_pick_list() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.create_pick_list",
			frm: this.frm
		})
	},

	make_work_order() {
		var me = this;
		this.frm.call({
			doc: this.frm.doc,
			method: 'get_work_order_items',
			callback: function(r) {
				if(!r.message) {
					daffy.msgprint({
						title: __('Work Order not created'),
						message: __('No Items with Bill of Materials to Manufacture'),
						indicator: 'orange'
					});
					return;
				}
				else if(!r.message) {
					daffy.msgprint({
						title: __('Work Order not created'),
						message: __('Work Order already created for all items with BOM'),
						indicator: 'orange'
					});
					return;
				} else {
					const fields = [{
						label: 'Items',
						fieldtype: 'Table',
						fieldname: 'items',
						description: __('Select BOM and Qty for Production'),
						fields: [{
							fieldtype: 'Read Only',
							fieldname: 'item_code',
							label: __('Item Code'),
							in_list_view: 1
						}, {
							fieldtype: 'Link',
							fieldname: 'bom',
							options: 'BOM',
							reqd: 1,
							label: __('Select BOM'),
							in_list_view: 1,
							get_query: function (doc) {
								return { filters: { item: doc.item_code } };
							}
						}, {
							fieldtype: 'Float',
							fieldname: 'pending_qty',
							reqd: 1,
							label: __('Qty'),
							in_list_view: 1
						}, {
							fieldtype: 'Data',
							fieldname: 'sales_order_item',
							reqd: 1,
							label: __('Sales Order Item'),
							hidden: 1
						}],
						data: r.message,
						get_data: () => {
							return r.message
						}
					}]
					var d = new daffy.ui.Dialog({
						title: __('Select Items to Manufacture'),
						fields: fields,
						primary_action: function() {
							var data = d.get_values();
							me.frm.call({
								method: 'make_work_orders',
								args: {
									items: data,
									company: me.frm.doc.company,
									sales_order: me.frm.docname,
									project: me.frm.project
								},
								freeze: true,
								callback: function(r) {
									if(r.message) {
										daffy.msgprint({
											message: __('Work Orders Created: {0}',
												[r.message.map(function(d) {
													return repl('<a href="#Form/Work Order/%(name)s">%(name)s</a>', {name:d})
												}).join(', ')]),
											indicator: 'green'
										})
									}
									d.hide();
								}
							});
						},
						primary_action_label: __('Create')
					});
					d.show();
				}
			}
		});
	},

	order_type: function() {
		this.toggle_delivery_date();
	},

	tc_name: function() {
		this.get_terms();
	},

	make_material_request: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_material_request",
			frm: this.frm
		})
	},

	skip_delivery_note: function() {
		this.toggle_delivery_date();
	},

	toggle_delivery_date: function() {
		this.frm.fields_dict.items.grid.toggle_reqd("delivery_date",
			(this.frm.doc.order_type == "Sales" && !this.frm.doc.skip_delivery_note));
	},

	make_raw_material_request: function() {
		var me = this;
		this.frm.call({
			doc: this.frm.doc,
			method: 'get_work_order_items',
			args: {
				for_raw_material_request: 1
			},
			callback: function(r) {
				if(!r.message) {
					daffy.msgprint({
						message: __('No Items with Bill of Materials.'),
						indicator: 'orange'
					});
					return;
				}
				else {
					me.make_raw_material_request_dialog(r);
				}
			}
		});
	},

	make_raw_material_request_dialog: function(r) {
		var fields = [
			{fieldtype:'Check', fieldname:'include_exploded_items',
				label: __('Include Exploded Items')},
			{fieldtype:'Check', fieldname:'ignore_existing_ordered_qty',
				label: __('Ignore Existing Ordered Qty')},
			{
				fieldtype:'Table', fieldname: 'items',
				description: __('Select BOM, Qty and For Warehouse'),
				fields: [
					{fieldtype:'Read Only', fieldname:'item_code',
						label: __('Item Code'), in_list_view:1},
					{fieldtype:'Link', fieldname:'warehouse', options: 'Warehouse',
						label: __('For Warehouse'), in_list_view:1},
					{fieldtype:'Link', fieldname:'bom', options: 'BOM', reqd: 1,
						label: __('BOM'), in_list_view:1, get_query: function(doc) {
							return {filters: {item: doc.item_code}};
						}
					},
					{fieldtype:'Float', fieldname:'required_qty', reqd: 1,
						label: __('Qty'), in_list_view:1},
				],
				data: r.message,
				get_data: function() {
					return r.message
				}
			}
		]
		var d = new daffy.ui.Dialog({
			title: __("Items for Raw Material Request"),
			fields: fields,
			primary_action: function() {
				var data = d.get_values();
				me.frm.call({
					method: 'accu360.selling.doctype.sales_order.sales_order.make_raw_material_request',
					args: {
						items: data,
						company: me.frm.doc.company,
						sales_order: me.frm.docname,
						project: me.frm.project
					},
					freeze: true,
					callback: function(r) {
						if(r.message) {
							daffy.msgprint(__('Material Request {0} submitted.',
							['<a href="#Form/Material Request/'+r.message.name+'">' + r.message.name+ '</a>']));
						}
						d.hide();
						me.frm.reload_doc();
					}
				});
			},
			primary_action_label: __('Create')
		});
		d.show();
	},

	make_delivery_note_based_on_delivery_date: function() {
		var me = this;

		var delivery_dates = [];
		$.each(this.frm.doc.items || [], function(i, d) {
			if(!delivery_dates.includes(d.delivery_date)) {
				delivery_dates.push(d.delivery_date);
			}
		});

		var item_grid = this.frm.fields_dict["items"].grid;
		if(!item_grid.get_selected().length && delivery_dates.length > 1) {
			var dialog = new daffy.ui.Dialog({
				title: __("Select Items based on Delivery Date"),
				fields: [{fieldtype: "HTML", fieldname: "dates_html"}]
			});

			var html = $(`
				<div style="border: 1px solid #d1d8dd">
					<div class="list-item list-item--head">
						<div class="list-item__content list-item__content--flex-2">
							${__('Delivery Date')}
						</div>
					</div>
					${delivery_dates.map(date => `
						<div class="list-item">
							<div class="list-item__content list-item__content--flex-2">
								<label>
								<input type="checkbox" data-date="${date}" checked="checked"/>
								${daffy.datetime.str_to_user(date)}
								</label>
							</div>
						</div>
					`).join("")}
				</div>
			`);

			var wrapper = dialog.fields_dict.dates_html.$wrapper;
			wrapper.html(html);

			dialog.set_primary_action(__("Select"), function() {
				var dates = wrapper.find('input[type=checkbox]:checked')
					.map((i, el) => $(el).attr('data-date')).toArray();

				if(!dates) return;

				$.each(dates, function(i, d) {
					$.each(item_grid.grid_rows || [], function(j, row) {
						if(row.doc.delivery_date == d) {
							row.doc.__checked = 1;
						}
					});
				})
				me.make_delivery_note();
				dialog.hide();
			});
			dialog.show();
		} else {
			this.make_delivery_note();
		}
	},

	make_delivery_note: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_delivery_note",
			frm: this.frm
		})
	},

	make_sales_invoice: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_sales_invoice",
			frm: this.frm
		})
	},

	make_maintenance_schedule: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_maintenance_schedule",
			frm: this.frm
		})
	},

	make_project: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_project",
			frm: this.frm
		})
	},

	make_inter_company_order: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_inter_company_purchase_order",
			frm: this.frm
		});
	},

	make_maintenance_visit: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.selling.doctype.sales_order.sales_order.make_maintenance_visit",
			frm: this.frm
		})
	},

	make_purchase_order: function(){
		let pending_items = this.frm.doc.items.some((item) =>{
			let pending_qty = flt(item.stock_qty) - flt(item.ordered_qty);
			return pending_qty > 0;
		})
		if(!pending_items){
			daffy.throw({message: __("Purchase Order already created for all Sales Order items"), title: __("Note")});
		}

		var me = this;
		var dialog = new daffy.ui.Dialog({
			title: __("Select Items"),
			fields: [
				{
					"fieldtype": "Check",
					"label": __("Against Default Supplier"),
					"fieldname": "against_default_supplier",
					"default": 0
				},
				{
					fieldname: 'items_for_po', fieldtype: 'Table', label: 'Select Items',
					fields: [
						{
							fieldtype:'Data',
							fieldname:'item_code',
							label: __('Item'),
							read_only:1,
							in_list_view:1
						},
						{
							fieldtype:'Data',
							fieldname:'item_name',
							label: __('Item name'),
							read_only:1,
							in_list_view:1
						},
						{
							fieldtype:'Float',
							fieldname:'pending_qty',
							label: __('Pending Qty'),
							read_only: 1,
							in_list_view:1
						},
						{
							fieldtype:'Link',
							read_only:1,
							fieldname:'uom',
							label: __('UOM'),
							in_list_view:1,
						},
						{
							fieldtype:'Data',
							fieldname:'supplier',
							label: __('Supplier'),
							read_only:1,
							in_list_view:1
						},
					]
				}
			],
			primary_action_label: 'Create Purchase Order',
			primary_action (args) {
				if (!args) return;

				let selected_items = dialog.fields_dict.items_for_po.grid.get_selected_children();
				if(selected_items.length == 0) {
					daffy.throw({message: 'Please select Items from the Table', title: __('Items Required'), indicator:'blue'})
				}

				dialog.hide();

				var method = args.against_default_supplier ? "make_purchase_order_for_default_supplier" : "make_purchase_order"
				return daffy.call({
					method: "accu360.selling.doctype.sales_order.sales_order." + method,
					freeze: true,
					freeze_message: __("Creating Purchase Order ..."),
					args: {
						"source_name": me.frm.doc.name,
						"selected_items": selected_items
					},
					freeze: true,
					callback: function(r) {
						if(!r.exc) {
							if (!args.against_default_supplier) {
								daffy.model.sync(r.message);
								daffy.set_route("Form", r.message.doctype, r.message.name);
							}
							else {
								daffy.route_options = {
									"sales_order": me.frm.doc.name
								}
								daffy.set_route("List", "Purchase Order");
							}
						}
					}
				})
			}
		});

		dialog.fields_dict["against_default_supplier"].df.onchange = () => set_po_items_data(dialog);

		function set_po_items_data (dialog) {
			var against_default_supplier = dialog.get_value("against_default_supplier");
			var items_for_po = dialog.get_value("items_for_po");

			if (against_default_supplier) {
				let items_with_supplier = items_for_po.filter((item) => item.supplier)

				dialog.fields_dict["items_for_po"].df.data = items_with_supplier;
				dialog.get_field("items_for_po").refresh();
			} else {
				let po_items = [];
				me.frm.doc.items.forEach(d => {
					let pending_qty = (flt(d.stock_qty) - flt(d.ordered_qty)) / flt(d.conversion_factor);
					if (pending_qty > 0) {
						po_items.push({
							"doctype": "Sales Order Item",
							"name": d.name,
							"item_name": d.item_name,
							"item_code": d.item_code,
							"pending_qty": pending_qty,
							"uom": d.uom,
							"supplier": d.supplier
						});
					}
				});

				dialog.fields_dict["items_for_po"].df.data = po_items;
				dialog.get_field("items_for_po").refresh();
			}
		}

		set_po_items_data(dialog);
		dialog.get_field("items_for_po").grid.only_sortable();
		dialog.get_field("items_for_po").refresh();
		dialog.wrapper.find('.grid-heading-row .grid-row-check').click();
		dialog.show();
	},

	hold_sales_order: function(){
		var me = this;
		var d = new daffy.ui.Dialog({
			title: __('Reason for Hold'),
			fields: [
				{
					"fieldname": "reason_for_hold",
					"fieldtype": "Text",
					"reqd": 1,
				}
			],
			primary_action: function() {
				var data = d.get_values();
				daffy.call({
					method: "daffy.desk.form.utils.add_comment",
					args: {
						reference_doctype: me.frm.doctype,
						reference_name: me.frm.docname,
						content: __('Reason for hold: ')+data.reason_for_hold,
						comment_email: daffy.session.user
					},
					callback: function(r) {
						if(!r.exc) {
							me.update_status('Hold', 'On Hold')
							d.hide();
						}
					}
				});
			}
		});
		d.show();
	},
	close_sales_order: function(){
		this.frm.cscript.update_status("Close", "Closed")
	},
	update_status: function(label, status){
		var doc = this.frm.doc;
		var me = this;
		daffy.ui.form.is_saving = true;
		daffy.call({
			method: "accu360.selling.doctype.sales_order.sales_order.update_status",
			args: {status: status, name: doc.name},
			callback: function(r){
				me.frm.reload_doc();
			},
			always: function() {
				daffy.ui.form.is_saving = false;
			}
		});
	}
});
$.extend(cur_frm.cscript, new accu360.selling.SalesOrderController({frm: cur_frm}));
