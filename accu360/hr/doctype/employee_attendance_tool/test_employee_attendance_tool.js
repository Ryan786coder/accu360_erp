QUnit.module('hr');

QUnit.test("Test: Employee attendance tool [HR]", function (assert) {
	assert.expect(2);
	let done = assert.async();
	let today_date = daffy.datetime.nowdate();
	let date_of_attendance = daffy.datetime.add_days(today_date, -2);	// previous day

	daffy.run_serially([
		// create employee
		() => {
			return daffy.tests.make('Employee', [
				{salutation: "Mr"},
				{employee_name: "Test Employee 2"},
				{company: "For Testing"},
				{date_of_joining: daffy.datetime.add_months(today_date, -2)},	// joined 2 month from now
				{date_of_birth: daffy.datetime.add_months(today_date, -240)},	// age is 20 years
				{employment_type: "Test Employment type"},
				{holiday_list: "Test Holiday list"},
				{branch: "Test Branch"},
				{department: "Test Department"},
				{designation: "Test Designation"}
			]);
		},
		() => daffy.set_route("Form", "Employee Attendance Tool"),
		() => daffy.timeout(0.5),
		() => assert.equal("Employee Attendance Tool", cur_frm.doctype,
			"Form for Employee Attendance Tool opened successfully."),
		// set values in form
		() => cur_frm.set_value("date", date_of_attendance),
		() => cur_frm.set_value("branch", "Test Branch"),
		() => cur_frm.set_value("department", "Test Department"),
		() => cur_frm.set_value("company", "For Testing"),
		() => daffy.timeout(1),
		() => daffy.click_button('Check all'),
		() => daffy.click_button('Mark Present'),
		// check if attendance is marked
		() => daffy.set_route("List", "Attendance", "List"),
		() => daffy.timeout(1),
		() => {
			return daffy.call({
				method: "daffy.client.get_list",
				args: {
					doctype: "Employee",
					filters: {
						"branch": "Test Branch",
						"department": "Test Department",
						"company": "For Testing",
						"status": "Active"
					}
				},
				callback: function(r) {
					let marked_attendance = cur_list.data.filter(d => d.attendance_date == date_of_attendance);
					assert.equal(marked_attendance.length, r.message.length,
						'all the attendance are marked for correct date');
				}
			});
		},
		() => done()
	]);
});