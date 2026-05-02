// Copyright (c) 2021, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Partial Bank Entry', {
	on_submit: function(frm)
	{
		daffy.call({
			doc: cur_frm.doc,
			method: "make_payment_entry",
			callback: function() {

				daffy.set_route(
					'List', 'Journal Entry', {"Journal Entry Account.reference_name": frm.doc.payroll_entry}
				);  	
			},
			freeze: true,
			freeze_message: __("Creating Payment Entries......")
		});
	}

});
