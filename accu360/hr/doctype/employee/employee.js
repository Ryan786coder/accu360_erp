// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.provide("accu360.hr");
accu360.hr.EmployeeController = daffy.ui.form.Controller.extend({
	setup: function() {
		this.frm.fields_dict.user_id.get_query = function(doc, cdt, cdn) {
			return {
				query: "daffy.core.doctype.user.user.user_query",
				filters: {ignore_user_type: 1}
			}
		}
		this.frm.fields_dict.reports_to.get_query = function(doc, cdt, cdn) {
			return { query: "accu360.controllers.queries.employee_query"} }
	},

	refresh: function() {
		var me = this;
		accu360.toggle_naming_series();
		
	},

	date_of_birth: function() {
		return cur_frm.call({
			method: "get_retirement_date",
			args: {date_of_birth: this.frm.doc.date_of_birth}
		});
	},

	salutation: function() {
		if(this.frm.doc.salutation) {
			this.frm.set_value("gender", {
				"Mr": "Male",
				"Ms": "Female"
			}[this.frm.doc.salutation]);
		}
	},

});
daffy.ui.form.on('Employee',{
	setup: function(frm) {
		frm.set_query("leave_policy", function() {
			return {
				"filters": {
					"docstatus": 1
				}
			};
		});
	},
	onload:function(frm) {
		frm.set_query("department", function() {
			return {
				"filters": {
					"company": frm.doc.company,
				}
			};
		});
	},

	validate: function(frm) {
		if(frm.doc.not_auto_shift==1){
			if(frm.doc.auto_shift==1){
				msgprint('Cannot mark Auto-Shift as Shift is already been assigned.');
       				validated = false;
			}
		}
	},
	
	refresh: function(frm) {
		frm.set_query("salary_structure", function() {
			return {
				"filters": {
					"docstatus": 1,
				}
			};
		});	


		frm.set_query("income_tax_slab", function() {
			return {
				filters: {
					company: frm.doc.company,
					docstatus: 1,
					disabled: 0
				}
			}
		});
	},
	salary_sagregation_overview: function(frm) {
		daffy.call({
           	 method: "salary_structure_",
           	 doc: frm.doc,
           	 callback: function(doc) 
           	 {
           
               	 	frm.refresh_fields();
           	 }
         });
	},

	assignment: function(frm) {
		daffy.call({
       		 method: 'daffy.client.submit',
       		 args: {
         	   doc: {
             	   doctype: 'Salary Structure Assignment',
              	  salary_structure:frm.doc.salary_structure,
              	  employee:frm.doc.name,
              	  from_date:frm.doc.from_date,
              	  base:frm.doc.gross_salary,
              	  deduct_full_tax_on_selected_payroll_date:frm.doc.deduct_full_tax_on_selected_payroll_date,
              	  overwrite_salary_structure_amount:frm.doc.overwrite_salary_structure_amount,
              	  payroll_date:frm.doc.payroll_date,
              	  income_tax_slab:frm.doc.income_tax_slab
          	  }
       		 },
       	 callback: function(doc) 
       	 {
            msgprint("Assignment done");
        }
        });	
	},

	prefered_contact_email:function(frm){		
		frm.events.update_contact(frm)		
	},
	personal_email:function(frm){
		frm.events.update_contact(frm)
	},
	company_email:function(frm){
		frm.events.update_contact(frm)
	},
	user_id:function(frm){
		frm.events.update_contact(frm)
	},
	update_contact:function(frm){
		var prefered_email_fieldname = daffy.model.scrub(frm.doc.prefered_contact_email) || 'user_id';
		frm.set_value("prefered_email",
			frm.fields_dict[prefered_email_fieldname].value)
	},
	status: function(frm) {
		return frm.call({
			method: "deactivate_sales_person",
			args: {
				employee: frm.doc.employee,
				status: frm.doc.status
			}
		});
	},
	create_user: function(frm) {
		if (!frm.doc.prefered_email)
		{
			daffy.throw(__("Please enter Preferred Contact Email"))
		}
		daffy.call({
			method: "accu360.hr.doctype.employee.employee.create_user",
			args: { employee: frm.doc.name, email: frm.doc.prefered_email },
			callback: function(r)
			{
				frm.set_value("user_id", r.message)
			}
		});
	}
});
cur_frm.cscript = new accu360.hr.EmployeeController({frm: cur_frm});
