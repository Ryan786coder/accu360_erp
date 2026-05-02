// Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
// License: GNU General Public License v3. See license.txt

daffy.ui.form.on('Appraisal', {
	setup: function(frm) {
		frm.add_fetch('employee', 'company', 'company');
		frm.add_fetch('employee', 'employee_name', 'employee_name');
		frm.fields_dict.employee.get_query = function(doc,cdt,cdn) {
			return{	query: "accu360.controllers.queries.employee_query" }
		};
	},

  onload: function(frm) {
		if(!frm.doc.status) {
			frm.set_value('status', 'Draft');
		}
	},
	
  kra_template: function(frm) {
		frm.doc.goals = [];
		accu360.utils.map_current_doc({
			method: "accu360.hr.doctype.appraisal.appraisal.fetch_appraisal_template",
			source_name: frm.doc.kra_template,
			frm: frm
		});
	},
	
  calculate_total: function(frm) {
		let goals = frm.doc.goals || [];
		let total =0;
		for(let i = 0; i<goals.length; i++){
			total = flt(total)+flt(goals[i].score_earned)
		}
		frm.set_value('total_score', total);
	}
});

daffy.ui.form.on('Appraisal Goal', {
	score: function(frm, cdt, cdn) {
		var d = locals[cdt][cdn];
		if (d.score) {
			if (flt(d.score) > 5) {
				daffy.msgprint(__("Score must be less than or equal to 5"));
				d.score = 0;
				refresh_field('score', d.name, 'goals');
			}
			d.score_earned = flt(d.per_weightage*d.score, precision("score_earned", d))/100;
		} else {
			d.score_earned = 0;
		}
		refresh_field('score_earned', d.name, 'goals');
    frm.trigger('calculate_total');
	}
});