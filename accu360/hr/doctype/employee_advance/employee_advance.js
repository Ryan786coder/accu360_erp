// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Employee Advance', {
	setup: function(frm) {
		frm.add_fetch("employee", "company", "company");
		frm.add_fetch("company", "default_employee_advance_account", "advance_account");

		frm.set_query("employee", function() {
			return {
				filters: {
					"status": "Active"
				}
			};
		});

		frm.set_query("advance_account", function() {
			return {
				filters: {
					"root_type": "Asset",
					"is_group": 0,
					"company": frm.doc.company
				}
			};
		});
	},

	refresh: function(frm) {

		daffy.db.get_value('Additional Salary', {"emp_adv_ref": frm.doc.name}, 'name')
		.then(r => {
			if ($.isEmptyObject(r.message)){
			  if (frm.doc.docstatus === 1
				&& flt(frm.doc.claimed_amount) < flt(frm.doc.paid_amount) - flt(frm.doc.return_amount)
				&& daffy.model.can_create("Expense Claim")
				) {
					frm.add_custom_button(
					__("Expense Claim"),
					function() {
						frm.events.make_expense_claim(frm);
					},
					__('Create')
				);	
			  }

			  if (frm.doc.docstatus === 1
				&& (flt(frm.doc.claimed_amount) + flt(frm.doc.return_amount) < flt(frm.doc.paid_amount))
				&& daffy.model.can_create("Journal Entry")) {
	
				frm.add_custom_button(__("Return"),  function() {
					frm.trigger('make_return_entry');
				}, __('Create'));
			  }
		      }	
    		});

		
		if (frm.doc.docstatus===1
			&& (flt(frm.doc.paid_amount) < flt(frm.doc.advance_amount))
			&& daffy.model.can_create("Payment Entry")) {
			frm.add_custom_button(__('Payment'),
				function() { frm.events.make_payment_entry(frm); }, __('Create'));
		}
	},

	make_payment_entry: function(frm) {
		var method = "accu360.accounts.doctype.payment_entry.payment_entry.get_payment_entry";
		if(frm.doc.__onload && frm.doc.__onload.make_payment_via_journal_entry) {
			method = "accu360.hr.doctype.employee_advance.employee_advance.make_bank_entry"
		}
		return daffy.call({
			method: method,
			args: {
				"dt": frm.doc.doctype,
				"dn": frm.doc.name
			},
			callback: function(r) {
				var doclist = daffy.model.sync(r.message);
				daffy.set_route("Form", doclist[0].doctype, doclist[0].name);
			}
		});
	},

	make_expense_claim: function(frm) {
		return daffy.call({
			method: "accu360.hr.doctype.expense_claim.expense_claim.get_expense_claim",
			args: {
				"employee_name": frm.doc.employee,
				"company": frm.doc.company,
				"employee_advance_name": frm.doc.name,
				"posting_date": frm.doc.posting_date,
				"paid_amount": frm.doc.paid_amount,
				"claimed_amount": frm.doc.claimed_amount
			},
			callback: function(r) {
				const doclist = daffy.model.sync(r.message);
				daffy.set_route("Form", doclist[0].doctype, doclist[0].name);
			}
		});
	},

	make_return_entry: function(frm) {
		daffy.call({
			method: 'accu360.hr.doctype.employee_advance.employee_advance.make_return_entry',
			args: {
				'employee': frm.doc.employee,
				'company': frm.doc.company,
				'employee_advance_name': frm.doc.name,
				'return_amount': flt(frm.doc.paid_amount - frm.doc.claimed_amount),
				'advance_account': frm.doc.advance_account,
				'mode_of_payment': frm.doc.mode_of_payment
			},
			callback: function(r) {
				const doclist = daffy.model.sync(r.message);
				daffy.set_route('Form', doclist[0].doctype, doclist[0].name);
			}
		});
	},

	employee: function (frm) {
		if (frm.doc.employee) {
			return daffy.call({
				method: "accu360.hr.doctype.employee_advance.employee_advance.get_pending_amount",
				args: {
					"employee": frm.doc.employee,
					"posting_date": frm.doc.posting_date
				},
				callback: function(r) {
					frm.set_value("pending_amount",r.message);
				}
			});
		}
	},

	repay_unclaimed_amount_from_salary: function (frm) {
		if (frm.doc.repay_unclaimed_amount_from_salary == 1) {
			frm.set_df_property("salary_component", "reqd", 1);
			frm.set_df_property("payroll_date", "reqd", 1);
		}
		else{
			frm.set_df_property("salary_component", "reqd", 0);
			frm.set_df_property("payroll_date", "reqd", 0);
		}
	},



});
