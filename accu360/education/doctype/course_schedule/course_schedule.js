daffy.provide("education");

cur_frm.add_fetch("student_group", "course", "course")
daffy.ui.form.on("Course Schedule", {
	refresh: function(frm) {
		if (!frm.doc.__islocal) {
			frm.add_custom_button(__("Attendance"), function() {
				daffy.route_options = {
					based_on: "Course Schedule",
					course_schedule: frm.doc.name
				}
				daffy.set_route("Form", "Student Attendance Tool");
			});
		}
	}
});