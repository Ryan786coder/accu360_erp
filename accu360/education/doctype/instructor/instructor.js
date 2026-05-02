cur_frm.add_fetch("employee", "department", "department");
cur_frm.add_fetch("employee", "image", "image");

daffy.ui.form.on("Instructor", {
	employee: function(frm) {
		if(!frm.doc.employee) return;
		daffy.db.get_value('Employee', {name: frm.doc.employee}, 'company', (d) => {
			frm.set_query("department", function() {
				return {
					"filters": {
						"company": d.company,
					}
				};
			});

			frm.set_query("department", "instructor_log", function() {
				return {
					"filters": {
						"company": d.company,
					}
				};
			});
		});
	},
	refresh: function(frm) {
		if(!frm.doc.__islocal) {
			frm.add_custom_button(__("Student Group"), function() {
				daffy.route_options = {
					instructor: frm.doc.name
				}
				daffy.set_route("List", "Student Group");
			});
			frm.add_custom_button(__("Course Schedule"), function() {
				daffy.route_options = {
					instructor: frm.doc.name
				}
				daffy.set_route("List", "Course Schedule");
			});
			frm.add_custom_button(__("As Examiner"), function() {
				daffy.route_options = {
					examiner: frm.doc.name
				}
				daffy.set_route("List", "Assessment Plan");
			}, __("Assessment Plan"));
			frm.add_custom_button(__("As Supervisor"), function() {
				daffy.route_options = {
					supervisor: frm.doc.name
				}
				daffy.set_route("List", "Assessment Plan");
			}, __("Assessment Plan"));
		}
	}
});
