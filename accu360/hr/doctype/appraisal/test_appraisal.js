QUnit.module('hr');

QUnit.test("Test: Expense Claim [HR]", function (assert) {
	assert.expect(3);
	let done = assert.async();
	let employee_name;

	daffy.run_serially([
		// Creating Appraisal
		() => daffy.set_route('List','Appraisal','List'),
		() => daffy.timeout(0.3),
		() => daffy.click_button('Make a new Appraisal'),
		() => {
			cur_frm.set_value('kra_template','Test Appraisal 1'),
			cur_frm.set_value('start_date','2017-08-21'),
			cur_frm.set_value('end_date','2017-09-21');
		},
		() => daffy.timeout(1),
		() => daffy.model.set_value('Appraisal Goal','New Appraisal Goal 1','score',4),
		() => daffy.model.set_value('Appraisal Goal','New Appraisal Goal 1','score_earned',2),
		() => daffy.model.set_value('Appraisal Goal','New Appraisal Goal 2','score',4),
		() => daffy.model.set_value('Appraisal Goal','New Appraisal Goal 2','score_earned',2),
		() => daffy.timeout(1),
		() => daffy.db.get_value('Employee', {'employee_name': 'Test Employee 1'}, 'name'),
		(r) => {
			employee_name = r.message.name;
		},

		() => daffy.timeout(1),
		() => cur_frm.set_value('employee',employee_name),
		() => cur_frm.set_value('employee_name','Test Employee 1'),
		() => cur_frm.set_value('company','For Testing'),
		() => daffy.click_button('Calculate Total Score'),
		() => daffy.timeout(1),
		() => cur_frm.save(),
		() => daffy.timeout(1),
		() => cur_frm.save(),

		// Submitting the Appraisal
		() => daffy.click_button('Submit'),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(3),

		// Checking if the appraisal is correctly set for the employee
		() => {
			assert.equal('Submitted',cur_frm.get_field('status').value,
				'Appraisal is submitted');

			assert.equal('Test Employee 1',cur_frm.get_field('employee_name').value,
				'Appraisal is created for correct employee');

			assert.equal(4,cur_frm.get_field('total_score').value,
				'Total score is correctly calculated');
		},
		() => done()
	]);
});

