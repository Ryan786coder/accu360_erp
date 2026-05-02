{% include "accu360/regional/india/taxes.js" %}
{% include "accu360/regional/india/e_invoice/einvoice.js" %}

accu360.setup_auto_gst_taxation('Sales Invoice');
accu360.setup_einvoice_actions('Sales Invoice')

daffy.ui.form.on("Sales Invoice", {
	setup: function(frm) {
		frm.set_query('transporter', function() {
			return {
				filters: {
					'is_transporter': 1
				}
			};
		});

		frm.set_query('transporter_address', function (doc) {
			return {
				query: 'daffy.contacts.doctype.address.address.address_query',
				filters: {
					link_doctype: 'Supplier',
					link_name: doc.transporter
				}
			}
		});

		frm.set_query('driver', function(doc) {
			return {
				filters: {
					'transporter': doc.transporter
				}
			};
		});
	},

	refresh: function(frm) {
		if(frm.doc.docstatus == 1 && !frm.is_dirty()
			&& !frm.doc.is_return && !frm.doc.ewaybill) {

			frm.add_custom_button('E-Way Bill JSON', () => {
				daffy.call({
					method: 'accu360.regional.india.utils.generate_ewb_json',
					args: {
						'dt': frm.doc.doctype,
						'dn': [frm.doc.name]
					},
					callback: function(r) {
						if (r.message) {
							const args = {
								cmd: 'accu360.regional.india.utils.download_ewb_json',
								data: r.message,
								docname: frm.doc.name
							};
							open_url_post(daffy.request.url, args);
						}
					}
				});

			}, __("Create"));
		}
	},

});


