// Copyright (c) 2015, daffy Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.provide("accu360");
cur_frm.email_field = "email_id";

accu360.LeadController = daffy.ui.form.Controller.extend({
	setup: function () {
		this.frm.make_methods = {
			'Quotation': this.make_quotation,
			'Opportunity': this.create_opportunity
		}

		this.frm.fields_dict.customer.get_query = function (doc, cdt, cdn) {
			return { query: "accu360.controllers.queries.customer_query" }
		}

		this.frm.toggle_reqd("lead_name", !this.frm.doc.organization_lead);
	},

	onload: function () {
		if (cur_frm.fields_dict.lead_owner.df.options.match(/^User/)) {
			cur_frm.fields_dict.lead_owner.get_query = function (doc, cdt, cdn) {
				return { query: "daffy.core.doctype.user.user.user_query" }
			}
		}

		if (cur_frm.fields_dict.contact_by.df.options.match(/^User/)) {
			cur_frm.fields_dict.contact_by.get_query = function (doc, cdt, cdn) {
				return { query: "daffy.core.doctype.user.user.user_query" }
			}
		}
	},

	refresh: function () {
		var doc = this.frm.doc;
		accu360.toggle_naming_series();
		daffy.dynamic_link = { doc: doc, fieldname: 'name', doctype: 'Lead' }

		if(!doc.__islocal && doc.__onload && !doc.__onload.is_customer) {
			this.frm.add_custom_button(__("Customer"), this.create_customer, __('Create'));
			this.frm.add_custom_button(__("Opportunity"), this.create_opportunity, __('Create'));
			this.frm.add_custom_button(__("Quotation"), this.make_quotation, __('Create'));
		}

		if (!this.frm.doc.__islocal) {
			daffy.contacts.render_address_and_contact(cur_frm);
		} else {
			daffy.contacts.clear_address_and_contact(cur_frm);
		}
	},

	create_customer: function () {
		daffy.model.open_mapped_doc({
			method: "accu360.crm.doctype.lead.lead.make_customer",
			frm: cur_frm
		})
	},

	create_opportunity: function () {
		daffy.model.open_mapped_doc({
			method: "accu360.crm.doctype.lead.lead.make_opportunity",
			frm: cur_frm
		})
	},

	make_quotation: function () {
		daffy.model.open_mapped_doc({
			method: "accu360.crm.doctype.lead.lead.make_quotation",
			frm: cur_frm
		})
	},

	organization_lead: function () {
		this.frm.toggle_reqd("lead_name", !this.frm.doc.organization_lead);
		this.frm.toggle_reqd("company_name", this.frm.doc.organization_lead);
	},

	company_name: function () {
		if (this.frm.doc.organization_lead == 1) {
			this.frm.set_value("lead_name", this.frm.doc.company_name);
		}
	},

	contact_date: function () {
		if (this.frm.doc.contact_date) {
			let d = moment(this.frm.doc.contact_date);
			d.add(1, "hours");
			this.frm.set_value("ends_on", d.format(daffy.defaultDatetimeFormat));
		}
	}
});

daffy.ui.form.on("Lead", {
     		refresh: function(frm) {
                frm.set_query("level_1", function() {
                        return {
                                filters: [
                                 ["parent_territory", "=", "All Territories"]
                                ]
                        }
                });

        }
});

$.extend(cur_frm.cscript, new accu360.LeadController({ frm: cur_frm }));
