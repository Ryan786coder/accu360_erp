QUnit.module('Buying');

QUnit.test("test: purchase order with shipping rule", function(assert) {
	assert.expect(3);
	let done = assert.async();

	daffy.run_serially([
		() => {
			return daffy.tests.make('Purchase Order', [
				{supplier: 'Test Supplier'},
				{is_subcontracted: 'No'},
				{buying_price_list: 'Test-Buying-USD'},
				{currency: 'USD'},
				{"schedule_date": daffy.datetime.add_days(daffy.datetime.now_date(), 1)},
				{items: [
					[
						{"item_code": 'Test Product 4'},
						{"qty": 5},
						{"uom": 'Unit'},
						{"rate": 500 },
						{"schedule_date": daffy.datetime.add_days(daffy.datetime.now_date(), 1)},
						{"expected_delivery_date": daffy.datetime.add_days(daffy.datetime.now_date(), 5)},
						{"warehouse": 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company"))}
					]
				]},

				{shipping_rule:'Two Day Shipping'}
			]);
		},

		() => {
			// Check grand total
			assert.ok(cur_frm.doc.total_taxes_and_charges == 200, "Taxes and charges correct");
			assert.ok(cur_frm.doc.grand_total == 2700, "Grand total correct");
		},

		() => daffy.timeout(0.3),
		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(0.3),
		() => done()
	]);
});