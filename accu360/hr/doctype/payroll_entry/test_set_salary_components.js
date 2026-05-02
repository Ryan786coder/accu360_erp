QUnit.module('HR');

QUnit.test("test: Set Salary Components", function (assert) {
	assert.expect(5);
	let done = assert.async();

	daffy.run_serially([
		() => daffy.set_route('Form', 'Salary Component', 'Leave Encashment'),
		() => {
			var row = daffy.model.add_child(cur_frm.doc, "Salary Component Account", "accounts");
			row.company = 'For Testing';
			row.default_account = 'Salary - FT';
		},

		() => cur_frm.save(),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.accounts[0].default_account, 'Salary - FT'),

		() => daffy.set_route('Form', 'Salary Component', 'Basic'),
		() => {
			var row = daffy.model.add_child(cur_frm.doc, "Salary Component Account", "accounts");
			row.company = 'For Testing';
			row.default_account = 'Salary - FT';
		},

		() => cur_frm.save(),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.accounts[0].default_account, 'Salary - FT'),

		() => daffy.set_route('Form', 'Salary Component', 'Income Tax'),
		() => {
			var row = daffy.model.add_child(cur_frm.doc, "Salary Component Account", "accounts");
			row.company = 'For Testing';
			row.default_account = 'Salary - FT';
		},

		() => cur_frm.save(),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.accounts[0].default_account, 'Salary - FT'),

		() => daffy.set_route('Form', 'Salary Component', 'Arrear'),
		() => {
			var row = daffy.model.add_child(cur_frm.doc, "Salary Component Account", "accounts");
			row.company = 'For Testing';
			row.default_account = 'Salary - FT';
		},

		() => cur_frm.save(),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.accounts[0].default_account, 'Salary - FT'),

		() => daffy.set_route('Form', 'Company', 'For Testing'),
		() => cur_frm.set_value('default_payroll_payable_account', 'Payroll Payable - FT'),
		() => cur_frm.save(),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.default_payroll_payable_account, 'Payroll Payable - FT'),

		() => done()

	]);
});
