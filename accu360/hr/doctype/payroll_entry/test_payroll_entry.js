QUnit.module('HR');

QUnit.test("test: Payroll Entry", function (assert) {
	assert.expect(5);
	let done = assert.async();
	let employees, docname;

	daffy.run_serially([
		() => {
			return daffy.tests.make('Payroll Entry', [
				{company: 'For Testing'},
				{posting_date: daffy.datetime.add_days(daffy.datetime.nowdate(), 0)},
				{payroll_frequency: 'Monthly'},
				{cost_center: 'Main - '+daffy.get_abbr(daffy.defaults.get_default("Company"))}
			]);
		},

		() => daffy.timeout(1),
		() => {
			assert.equal(cur_frm.doc.company, 'For Testing');
			assert.equal(cur_frm.doc.posting_date, daffy.datetime.add_days(daffy.datetime.nowdate(), 0));
			assert.equal(cur_frm.doc.cost_center, 'Main - FT');
		},
		() => daffy.click_button('Get Employee Details'),
		() => {
			employees = cur_frm.doc.employees.length;
			docname = cur_frm.doc.name;
		},

		() => daffy.click_button('Submit'),
		() => daffy.timeout(1),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(5),

		() => daffy.click_button('View Salary Slip'),
		() => daffy.timeout(2),
		() => assert.equal(cur_list.data.length, employees),

		() => daffy.set_route('Form', 'Payroll Entry', docname),
		() => daffy.timeout(2),
		() => daffy.click_button('Submit Salary Slip'),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(5),

		() => daffy.click_button('Close'),
		() => daffy.timeout(1),

		() => daffy.click_button('View Salary Slip'),
		() => daffy.timeout(2),
		() => {
			let count = 0;
			for(var i = 0; i < employees; i++) {
				if(cur_list.data[i].docstatus == 1){
					count++;
				}
			}
			assert.equal(count, employees, "Salary Slip submitted for all employees");
		},

		() => done()
	]);
});
