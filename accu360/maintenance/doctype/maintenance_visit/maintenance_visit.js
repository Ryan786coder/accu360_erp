// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.provide("accu360.maintenance");

daffy.ui.form.on('Maintenance Visit', {
	refresh: function(frm) {
		//filters for serial_no based on item_code
		frm.set_query('serial_no', 'purposes', function(frm, cdt, cdn) {
			let item = locals[cdt][cdn];
			return {
				filters: {
					'item_code': item.item_code
				}
			};
		});
	},
	setup: function(frm) {
		frm.set_query('contact_person', accu360.queries.contact_query);
		frm.set_query('customer_address', accu360.queries.address_query);
		frm.set_query('customer', accu360.queries.customer);
	},
	onload: function(frm) {
		if (!frm.doc.status) {
			frm.set_value({status:'Draft'});
		}
		if (frm.doc.__islocal) {
			frm.set_value({mntc_date: daffy.datetime.get_today()});
		}
	},
	customer: function(frm) {
		accu360.utils.get_party_details(frm);
	},
	customer_address: function(frm) {
		accu360.utils.get_address_display(frm, 'customer_address', 'address_display');
	},
	contact_person: function(frm) {
		accu360.utils.get_contact_details(frm);
	}

})

// TODO commonify this code
accu360.maintenance.MaintenanceVisit = daffy.ui.form.Controller.extend({
	refresh: function() {
		daffy.dynamic_link = {doc: this.frm.doc, fieldname: 'customer', doctype: 'Customer'}

		var me = this;

		if (this.frm.doc.docstatus===0) {
			this.frm.add_custom_button(__('Maintenance Schedule'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.maintenance.doctype.maintenance_schedule.maintenance_schedule.make_maintenance_visit",
						source_doctype: "Maintenance Schedule",
						target: me.frm,
						setters: {
							customer: me.frm.doc.customer || undefined,
						},
						get_query_filters: {
							docstatus: 1,
							company: me.frm.doc.company
						}
					})
				}, __("Get items from"));
			this.frm.add_custom_button(__('Warranty Claim'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.support.doctype.warranty_claim.warranty_claim.make_maintenance_visit",
						source_doctype: "Warranty Claim",
						target: me.frm,
						date_field: "complaint_date",
						setters: {
							customer: me.frm.doc.customer || undefined,
						},
						get_query_filters: {
							status: ["in", "Open, Work in Progress"],
							company: me.frm.doc.company
						}
					})
				}, __("Get items from"));
			this.frm.add_custom_button(__('Sales Order'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.selling.doctype.sales_order.sales_order.make_maintenance_visit",
						source_doctype: "Sales Order",
						target: me.frm,
						setters: {
							customer: me.frm.doc.customer || undefined,
						},
						get_query_filters: {
							docstatus: 1,
							company: me.frm.doc.company,
							order_type: me.frm.doc.order_type,
						}
					})
				}, __("Get items from"));
		}
	},
});

$.extend(cur_frm.cscript, new accu360.maintenance.MaintenanceVisit({frm: cur_frm}));