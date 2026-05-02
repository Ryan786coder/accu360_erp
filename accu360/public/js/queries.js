// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// searches for enabled users
daffy.provide("accu360.queries");
$.extend(accu360.queries, {
	user: function() {
		return { query: "daffy.core.doctype.user.user.user_query" };
	},

	lead: function() {
		return { query: "accu360.controllers.queries.lead_query" };
	},

	customer: function() {
		return { query: "accu360.controllers.queries.customer_query" };
	},

	supplier: function() {
		return { query: "accu360.controllers.queries.supplier_query" };
	},

	item: function(filters) {
		var args = { query: "accu360.controllers.queries.item_query" };
		if(filters) args["filters"] = filters;
		return args;
	},

	bom: function() {
		return { query: "accu360.controllers.queries.bom" };
	},

	task: function() {
		return { query: "accu360.projects.utils.query_task" };
	},

	customer_filter: function(doc) {
		if(!doc.customer) {
			daffy.throw(__("Please set {0}", [__(daffy.meta.get_label(doc.doctype, "customer", doc.name))]));
		}

		return { filters: { customer: doc.customer } };
	},

	contact_query: function(doc) {
		if(daffy.dynamic_link) {
			if(!doc[daffy.dynamic_link.fieldname]) {
				daffy.throw(__("Please set {0}",
					[__(daffy.meta.get_label(doc.doctype, daffy.dynamic_link.fieldname, doc.name))]));
			}

			return {
				query: 'daffy.contacts.doctype.contact.contact.contact_query',
				filters: {
					link_doctype: daffy.dynamic_link.doctype,
					link_name: doc[daffy.dynamic_link.fieldname]
				}
			};
		}
	},

	address_query: function(doc) {
		if(daffy.dynamic_link) {
			if(!doc[daffy.dynamic_link.fieldname]) {
				daffy.throw(__("Please set {0}",
					[__(daffy.meta.get_label(doc.doctype, daffy.dynamic_link.fieldname, doc.name))]));
			}

			return {
				query: 'daffy.contacts.doctype.address.address.address_query',
				filters: {
					link_doctype: daffy.dynamic_link.doctype,
					link_name: doc[daffy.dynamic_link.fieldname]
				}
			};
		}
	},

	company_address_query: function(doc) {
		return {
			query: 'daffy.contacts.doctype.address.address.address_query',
			filters: { is_your_company_address: 1, link_doctype: 'Company', link_name: doc.company || '' }
		};
	},

	supplier_filter: function(doc) {
		if(!doc.supplier) {
			daffy.throw(__("Please set {0}", [__(daffy.meta.get_label(doc.doctype, "supplier", doc.name))]));
		}

		return { filters: { supplier: doc.supplier } };
	},

	lead_filter: function(doc) {
		if(!doc.lead) {
			daffy.throw(__("Please specify a {0}",
				[__(daffy.meta.get_label(doc.doctype, "lead", doc.name))]));
		}

		return { filters: { lead: doc.lead } };
	},

	not_a_group_filter: function() {
		return { filters: { is_group: 0 } };
	},

	employee: function() {
		return { query: "accu360.controllers.queries.employee_query" }
	},

	warehouse: function(doc) {
		return {
			filters: [
				["Warehouse", "company", "in", ["", cstr(doc.company)]],
				["Warehouse", "is_group", "=",0]

			]
		}
	}
});

accu360.queries.setup_queries = function(frm, options, query_fn) {
	var me = this;
	var set_query = function(doctype, parentfield) {
		var link_fields = daffy.meta.get_docfields(doctype, frm.doc.name,
			{"fieldtype": "Link", "options": options});
		$.each(link_fields, function(i, df) {
			if(parentfield) {
				frm.set_query(df.fieldname, parentfield, query_fn);
			} else {
				frm.set_query(df.fieldname, query_fn);
			}
		});
	};

	set_query(frm.doc.doctype);

	// warehouse field in tables
	$.each(daffy.meta.get_docfields(frm.doc.doctype, frm.doc.name, {"fieldtype": "Table"}),
		function(i, df) {
			set_query(df.options, df.fieldname);
		});
}

/* 	if item code is selected in child table
	then list down warehouses with its quantity
	else apply default filters.
*/
accu360.queries.setup_warehouse_query = function(frm){
	frm.set_query('warehouse', 'items', function(doc, cdt, cdn) {
		var row  = locals[cdt][cdn];
		var filters = accu360.queries.warehouse(frm.doc);
		if(row.item_code){
			$.extend(filters, {"query":"accu360.controllers.queries.warehouse_query"});
			filters["filters"].push(["Bin", "item_code", "=", row.item_code]);
		}
		return filters
	});
}
