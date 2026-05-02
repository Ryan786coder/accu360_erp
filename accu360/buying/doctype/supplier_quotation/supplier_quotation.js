// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

// attach required files
{% include 'accu360/public/js/controllers/buying.js' %};

accu360.buying.SupplierQuotationController = accu360.buying.BuyingController.extend({
	setup: function() {
		this.frm.custom_make_buttons = {
			'Purchase Order': 'Purchase Order',
			'Quotation': 'Quotation',
			'Subscription': 'Subscription'
		}

		this._super();
	},

	refresh: function() {
		var me = this;
		this._super();

		

		if (this.frm.doc.docstatus === 1) {
			cur_frm.add_custom_button(__("Purchase Order"), this.make_purchase_order,
				__('Create'));
			cur_frm.page.set_inner_btn_group_as_primary(__('Create'));
			cur_frm.add_custom_button(__("Quotation"), this.make_quotation,
				__('Create'));

			if(!this.frm.doc.auto_repeat) {
				cur_frm.add_custom_button(__('Subscription'), function() {
					accu360.utils.make_subscription(me.frm.doc.doctype, me.frm.doc.name)
				}, __('Create'))
			}
		}
		else if (this.frm.doc.docstatus===0) {

			this.frm.add_custom_button(__('Material Request'),
				function() {
					accu360.utils.map_current_doc({
						method: "accu360.stock.doctype.material_request.material_request.make_supplier_quotation",
						source_doctype: "Material Request",
						target: me.frm,
						setters: {
							company: me.frm.doc.company
						},
						get_query_filters: {
							material_request_type: "Purchase",
							docstatus: 1,
							status: ["!=", "Stopped"],
							per_ordered: ["<", 99.99]
						}
					})
				}, __("Get items from"));
		}
	},

	make_purchase_order: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.buying.doctype.supplier_quotation.supplier_quotation.make_purchase_order",
			frm: cur_frm
		})
	},
	make_quotation: function() {
		daffy.model.open_mapped_doc({
			method: "accu360.buying.doctype.supplier_quotation.supplier_quotation.make_quotation",
			frm: cur_frm
		})

	}
});

// for backward compatibility: combine new and previous states
$.extend(cur_frm.cscript, new accu360.buying.SupplierQuotationController({frm: cur_frm}));

cur_frm.fields_dict['items'].grid.get_field('project').get_query =
	function(doc, cdt, cdn) {
		return{
			filters:[
				['Project', 'status', 'not in', 'Completed, Cancelled']
			]
		}
	}

daffy.ui.form.on('Supplier Quotation Item', {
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
    }
});

daffy.ui.form.on("Supplier Quotation Item", "item_rate", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", d.qty*d.rate);
    //frm.refresh_field("amount");
});
daffy.ui.form.on("Supplier Quotation Item", "discount", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    
});
daffy.ui.form.on("Supplier Quotation Item", "qty", (frm, cdt, cdn) => {
    var d = locals[cdt][cdn];
    daffy.model.set_value(cdt, cdn,"rate", d.item_rate);
    frm.refresh_field("rate");
    daffy.model.set_value(cdt, cdn,"rate", d.rate-(d.discount/100 * d.rate));
    frm.refresh_field("rate");
    //daffy.model.set_value(cdt, cdn,"amount", (d.rate*d.qty)-(d.discount/100 * d.rate*d.qty));
    //frm.refresh_field("amount");
    
});
