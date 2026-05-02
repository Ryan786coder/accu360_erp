QUnit.module('Sales Order');

QUnit.test("test_sales_order_with_bypass_credit_limit_check", function(assert) {
//#PR : 10861, Author : ashish-greycube & jigneshpshah,  Email:mr.ashish.shah@gmail.com
	assert.expect(2);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.new_doc('Customer'),
		() => daffy.timeout(1),
		() => daffy.quick_entry.dialog.$wrapper.find('.edit-full').click(),
		() => daffy.timeout(1),
		() => cur_frm.set_value("customer_name", "Test Customer 10"),
		() => cur_frm.add_child('credit_limits', {
			'company': cur_frm.doc.company || '_Test Company'
			'credit_limit': 1000,
			'bypass_credit_limit_check': 1}),
		// save form
		() => cur_frm.save(),
		() => daffy.timeout(1),

		() => daffy.new_doc('Item'),
		() => daffy.timeout(1),
		() => daffy.quick_entry.dialog.$wrapper.find('.edit-full').click(),
		() => daffy.timeout(1),
		() => cur_frm.set_value("item_code", "Test Product 10"),
		() => cur_frm.set_value("item_group", "Products"),
		() => cur_frm.set_value("standard_rate", 100),
		// save form
		() => cur_frm.save(),
		() => daffy.timeout(1),

		() => {
			return daffy.tests.make('Sales Order', [
				{customer: 'Test Customer 5'},
				{items: [
					[
						{'delivery_date': daffy.datetime.add_days(daffy.defaults.get_default("year_end_date"), 1)},
						{'qty': 5},
						{'item_code': 'Test Product 10'},
					]
				]}

			]);
		},
		() => cur_frm.save(),
		() => daffy.tests.click_button('Submit'),
		() => assert.equal("Confirm", cur_dialog.title,'confirmation for submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(3),
		() => {

			assert.ok(cur_frm.doc.status=="To Deliver and Bill", "It is submited. Credit limit is NOT checked for sales order");


		},
		() => done()
	]);
});
