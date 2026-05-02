QUnit.module('accounts');

QUnit.test("test account", function(assert) {
	assert.expect(4);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.set_route('Tree', 'Account'),
		() => daffy.timeout(3),
		() => daffy.click_button('Expand All'),
		() => daffy.timeout(1),
		() => daffy.click_link('Debtors'),
		() => daffy.click_button('Edit'),
		() => daffy.timeout(1),
		() => {
			assert.ok(cur_frm.doc.root_type=='Asset');
			assert.ok(cur_frm.doc.report_type=='Balance Sheet');
			assert.ok(cur_frm.doc.account_type=='Receivable');
		},
		() => daffy.click_button('Ledger'),
		() => daffy.timeout(1),
		() => {
			// check if general ledger report shown
			assert.deepEqual(daffy.get_route(), ['query-report', 'General Ledger']);
			window.history.back();
			return daffy.timeout(1);
		},
		() => done()
	]);
});
