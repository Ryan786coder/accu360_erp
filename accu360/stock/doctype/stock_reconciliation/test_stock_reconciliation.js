QUnit.module('Stock');

QUnit.test("test Stock Reconciliation", function(assert) {
	assert.expect(1);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.set_route('List', 'Stock Reconciliation'),
		() => daffy.timeout(1),
		() => daffy.click_button('New'),
		() => cur_frm.set_value('company','For Testing'),
		() => daffy.click_button('Items'),
		() => {cur_dialog.set_value('warehouse','Stores - FT'); },
		() => daffy.timeout(0.5),
		() => daffy.click_button('Update'),
		() => {
			cur_frm.doc.items[0].qty = 150;
			cur_frm.refresh_fields('items');},
		() => daffy.timeout(0.5),
		() => cur_frm.set_value('expense_account','Stock Adjustment - FT'),
		() => cur_frm.set_value('cost_center','Main - FT'),
		() => cur_frm.save(),
		() => {
			// get_item_details
			assert.ok(cur_frm.doc.expense_account=='Stock Adjustment - FT', "expense_account correct");
		},
		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(0.3),
		() => done()
	]);
});

