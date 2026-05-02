// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt


{% include 'accu360/selling/sales_common.js' %}

daffy.ui.form.on('Quotation', {
	setup: function(frm) {
		frm.custom_make_buttons = {
			'Sales Order': 'Make Sales Order'
		},

		frm.set_query("quotation_to", function() {
			return{
				"filters": {
					"name": ["in", ["Customer", "Lead"]],
				}
			}
		});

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
	validate: function(frm) {
		if(!frm.doc.customer_gst_state_code){
			msgprint("Lead/Customer Address is Required.");
			validated = false;
		}
		if(!frm.doc.company_gst_state_code){
			msgprint("Company Address is Required.");
			validated = false;
		}
	},
	onload: function(frm) {

		if(frm.doc.party_name && frm.doc.company_address)
		{
			daffy.call({
			method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_co",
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

	  if(frm.doc.quotation_to=="Lead" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_lead",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }

		if(frm.doc.quotation_to=="Customer" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_customer",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }
	},

	onload_post_render: function(frm) {
		if(frm.doc.__islocal){
			daffy.call({
			method: "accu360.selling.doctype.quotation.quotation.get_company_address",
			callback: function(r) {
			   if(r.message){
				    frm.set_value("company_address", r.message);
				    frm.refresh_field("");
				}
			}
			});
		}
	},

	party_name: function(frm) {
		  if(frm.doc.quotation_to=="Lead" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_lead",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }

		if(frm.doc.quotation_to=="Customer" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_customer",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }

		},

	refresh: function(frm) {
		frm.trigger("set_label");
		frm.trigger("set_dynamic_field_label");


		if(frm.doc.party_name && frm.doc.company_address)
		{
			daffy.call({
			method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_co",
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

	  if(frm.doc.quotation_to=="Lead" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_lead",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }

		if(frm.doc.quotation_to=="Customer" && frm.doc.party_name)
	 {
		    
			daffy.call({
			    method: "accu360.selling.doctype.quotation.quotation.get_gst_state_number_customer",
			    args: {
			        'party_name': frm.doc.party_name
			    },
			    callback: function(r) {
			       if(r.message){
				  frm.set_value("customer_gst_state_code", r.message);
				  frm.refresh_field("");
				 }
			    }
		       });
		   }
	},

	quotation_to: function(frm) {
		frm.trigger("set_label");
		frm.trigger("toggle_reqd_lead_customer");
		frm.trigger("set_dynamic_field_label");
	},

	set_label: function(frm) {
		frm.fields_dict.customer_address.set_label(__(frm.doc.quotation_to + " Address"));
	}
});

cur_frm.add_fetch('company_address',  'gst_state_number',  'company_gst_state_code');
cur_frm.add_fetch('customer_address',  'gst_state_number',  'customer_gst_state_code');


daffy.ui.form.on('Quotation', {  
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

daffy.ui.form.on('Quotation', {  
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


daffy.ui.form.on('Quotation', {  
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

daffy.ui.form.on('Quotation', {  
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

accu360.selling.QuotationController = accu360.selling.SellingController.extend({
	onload: function(doc, dt, dn) {
		var me = this;
		this._super(doc, dt, dn);

	},
	party_name: function() {
		var me = this;
		accu360.utils.get_party_details(this.frm, null, null, function() {
			me.apply_price_list();
		});

		if(me.frm.doc.quotation_to=="Lead" && me.frm.doc.party_name) {
			me.frm.trigger("get_lead_details");
		}
	},
	refresh: function(doc, dt, dn) {
		this._super(doc, dt, dn);
		doctype = doc.quotation_to == 'Customer' ? 'Customer':'Lead';
		daffy.dynamic_link = {doc: this.frm.doc, fieldname: 'party_name', doctype: doctype}

		var me = this;

	

		if (doc.__islocal && !doc.valid_till) {
			if(daffy.boot.sysdefaults.quotation_valid_till){
				this.frm.set_value('valid_till', daffy.datetime.add_days(doc.transaction_date, daffy.boot.sysdefaults.quotation_valid_till));
			} else {
				this.frm.set_value('valid_till', daffy.datetime.add_months(doc.transaction_date, 1));
			}
		}

		if(doc.docstatus == 1 && doc.status!=='Lost') {
			if(!doc.valid_till || daffy.datetime.get_diff(doc.valid_till, daffy.datetime.get_today()) >= 0) {
				cur_frm.add_custom_button(__('Sales Order'),
					cur_frm.cscript['Make Sales Order'], __('Create'));
			}

			if(doc.status!=="Ordered") {
				this.frm.add_custom_button(__('Set as Lost'), () => {
						this.frm.trigger('set_as_lost_dialog');
					});
				}

			if(!doc.auto_repeat) {
				cur_frm.add_custom_button(__('Subscription'), function() {
					accu360.utils.make_subscription(doc.doctype, doc.name)
				}, __('Create'))
			}

			cur_frm.page.set_inner_btn_group_as_primary(__('Create'));
		}

		if (this.frm.doc.docstatus===0) {
			this.frm.add_custom_button(__('Opportunity'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.crm.doctype.opportunity.opportunity.make_quotation",
						source_doctype: "Opportunity",
						target: me.frm,
						setters: [
							{
								label: "Party",
								fieldname: "party_name",
								fieldtype: "Link",
								options: me.frm.doc.quotation_to,
								default: me.frm.doc.party_name || undefined
							},
							{
								label: "Opportunity Type",
								fieldname: "opportunity_type",
								fieldtype: "Link",
								options: "Opportunity Type",
								default: me.frm.doc.order_type || undefined
							}
						],
						get_query_filters: {
							status: ["not in", ["Lost", "Closed"]],
							company: me.frm.doc.company
						}
					})
				}, __("Get items from"), "btn-default");
		}

		this.toggle_reqd_lead_customer();

	},

	set_dynamic_field_label: function(){
		if (this.frm.doc.quotation_to == "Customer")
		{
			this.frm.set_df_property("party_name", "label", "Customer");
			this.frm.fields_dict.party_name.get_query = null;
		}

		if (this.frm.doc.quotation_to == "Lead")
		{
			this.frm.set_df_property("party_name", "label", "Lead");

			this.frm.fields_dict.party_name.get_query = function() {
				return{	query: "accu360.controllers.queries.lead_query" }
			}
		}
	},

	toggle_reqd_lead_customer: function() {
		var me = this;

		// to overwrite the customer_filter trigger from queries.js
		this.frm.toggle_reqd("party_name", this.frm.doc.quotation_to);
		this.frm.set_query('customer_address', this.address_query);
		this.frm.set_query('shipping_address_name', this.address_query);
	},

	tc_name: function() {
		this.get_terms();
	},

	address_query: function(doc) {
		return {
			query: 'daffy.contacts.doctype.address.address.address_query',
			filters: {
				link_doctype: daffy.dynamic_link.doctype,
				link_name: doc.party_name
			}
		};
	},

	validate_company_and_party: function(party_field) {
		if(!this.frm.doc.quotation_to) {
			daffy.msgprint(__("Please select a value for {0} quotation_to {1}", [this.frm.doc.doctype, this.frm.doc.name]));
			return false;
		} else if (this.frm.doc.quotation_to == "Lead") {
			return true;
		} else {
			return this._super(party_field);
		}
	},

	get_lead_details: function() {
		var me = this;
		if(!this.frm.doc.quotation_to === "Lead") {
			return;
		}

		daffy.call({
			method: "accu360.crm.doctype.lead.lead.get_lead_details",
			args: {
				'lead': this.frm.doc.party_name,
				'posting_date': this.frm.doc.transaction_date,
				'company': this.frm.doc.company,
			},
			callback: function(r) {
				if(r.message) {
					me.frm.updating_party_details = true;
					me.frm.set_value(r.message);
					me.frm.refresh();
					me.frm.updating_party_details = false;

				}
			}
		})
	}
});

cur_frm.script_manager.make(accu360.selling.QuotationController);

cur_frm.cscript['Make Sales Order'] = function() {
	daffy.model.open_mapped_doc({
		method: "accu360.selling.doctype.quotation.quotation.make_sales_order",
		frm: cur_frm
	})
}

daffy.ui.form.on('Quotation Item', {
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

daffy.ui.form.on("Quotation Item", "item_rate", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", d.qty*d.rate);
    //frm.refresh_field("amount");
});
daffy.ui.form.on("Quotation Item", "discount", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    
});
daffy.ui.form.on("Quotation Item", "qty", (frm, cdt, cdn) => {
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

daffy.ui.form.on("Quotation Item", "items_on_form_rendered", "packed_items_on_form_rendered", function(frm, cdt, cdn) {
	// enable tax_amount field if Actual
})

daffy.ui.form.on("Quotation Item", "stock_balance", function(frm, cdt, cdn) {
	var d = daffy.model.get_doc(cdt, cdn);
	daffy.route_options = {"item_code": d.item_code};
	daffy.set_route("query-report", "Stock Balance");
})