QUnit.module('Buying');

QUnit.test("test: purchase order with get items", function(assert) {
	assert.expect(4);
	let done = assert.async();

	daffy.run_serially([
		() => {
			return daffy.tests.make('Purchase Order', [
				{supplier: 'Test Supplier'},
				{is_subcontracted: 'No'},
				{buying_price_list: 'Test-Buying-USD'},
				{currency: 'USD'},
				{items: [
					[
						{"item_code": 'Test Product 4'},
						{"qty": 5},
						{"schedule_date": daffy.datetime.add_days(daffy.datetime.now_date(), 1)},
						{"expected_delivery_date": daffy.datetime.add_days(daffy.datetime.now_date(), 5)},
						{"warehouse": 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company"))}
					]
				]}
			]);
		},

		() => {
			assert.ok(cur_frm.doc.supplier_name == 'Test Supplier', "Supplier name correct");
		},

		() => daffy.timeout(0.3),
		() => daffy.click_button('Get items from'),
		() => daffy.timeout(0.3),

		() => daffy.click_link('Product Bundle'),
		() => daffy.timeout(0.5),

		() => cur_dialog.set_value('product_bundle', 'Computer'),
		() => daffy.click_button('Get Items'),
		() => daffy.timeout(1),

		// Check if items are fetched from Product Bundle
		() => {
			assert.ok(cur_frm.doc.items[1].item_name == 'CPU', "Product bundle item 1 correct");
			assert.ok(cur_frm.doc.items[2].item_name == 'Screen', "Product bundle item 2 correct");
			assert.ok(cur_frm.doc.items[3].item_name == 'Keyboard', "Product bundle item 3 correct");
		},

		() => cur_frm.doc.items[1].warehouse = 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company")),
		() => cur_frm.doc.items[2].warehouse = 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company")),
		() => cur_frm.doc.items[3].warehouse = 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company")),

		() => cur_frm.save(),
		() => daffy.timeout(1),

		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(0.3),

		() => done()
	]);
});