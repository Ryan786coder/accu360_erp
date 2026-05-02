// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Loan Closure', {
	// refresh: function(frm) {

	// }

	setup: function(frm) {
		frm.set_query('loan', function() {
			return {
				filters: [
					['Loan', 'docstatus', '=', 1],
					['Loan', 'status', '=','Disbursed'],
					['Loan', 'total_payment', '>','total_amount_paid']
				]
			}
		});
	},

	on_submit: function(frm){
		daffy.call({
			method:"accu360.hr.doctype.loan_closure.loan_closure.make_loan_closure_entry",
			args: {
				"loan_closure": frm.doc.name,
				"loan": frm.doc.loan,
				"total_payment": frm.doc.closure_amount,
				"closure_charge": frm.doc.closure_charge
			},
			callback: function(r) {
				if (r.message)
					var doc = daffy.model.sync(r.message)[0];
				daffy.set_route("Form", doc.doctype, doc.name);
			}
		});
	},

	loan: function(frm) {
	   if(frm.doc.loan){
		daffy.call({
			doc: frm.doc,
			method:"set_loan_details",
			args: {"loan": frm.doc.loan},
			callback: function(r) {
				console.log(r.message);

				if(r.message){
					frm.set_value("loan_amount", r.message.loan_amount);
					frm.set_value("paid_amount", r.message.paid_amount);
					frm.set_value("pre_closure_percent", r.message.pre_closure_percent);
					frm.set_value("closure_charge", r.message.closure_charge);
					frm.set_value("balance_left", r.message.balance_left);
					frm.set_value("closure_amount", r.message.closure_amount);
				}

				frm.refresh_fields();

		       }
		});	
	  }
	}
});
