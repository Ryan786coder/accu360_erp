QUnit.module('Buying');

QUnit.test("test: purchase order receipt", function(assert) {
	assert.expect(5);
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
						{"item_code": 'Test Product 1'},
						{"schedule_date": daffy.datetime.add_days(daffy.datetime.now_date(), 1)},
						{"expected_delivery_date": daffy.datetime.add_days(daffy.datetime.now_date(), 5)},
						{"qty": 5},
						{"uom": 'Unit'},
						{"rate": 100},
						{"warehouse": 'Stores - '+daffy.get_abbr(daffy.defaults.get_default("Company"))}
					]
				]},
			]);
		},

		() => {

			// Check supplier and item details
			assert.ok(cur_frm.doc.supplier_name == 'Test Supplier', "Supplier name correct");
			assert.ok(cur_frm.doc.items[0].item_name == 'Test Product 1', "Item name correct");
			assert.ok(cur_frm.doc.items[0].description == 'Test Product 1', "Description correct");
			assert.ok(cur_frm.doc.items[0].qty == 5, "Quantity correct");

		},

		() => daffy.timeout(1),

		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),

		() => daffy.timeout(1.5),
		() => daffy.click_button('Close'),
		() => daffy.timeout(0.3),

		// Make Purchase Receipt
		() => daffy.click_button('Make'),
		() => daffy.timeout(0.3),

		() => daffy.click_link('Receipt'),
		() => daffy.timeout(2),

		() => cur_frm.save(),

		// Save and submit Purchase Receipt
		() => daffy.timeout(1),
		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(1),

		// View Purchase order in Stock Ledger
		() => daffy.click_button('View'),
		() => daffy.timeout(0.3),

		() => daffy.click_link('Stock Ledger'),
		() => daffy.timeout(2),
		() => {
			assert.ok($('div.slick-cell.l2.r2 > a').text().includes('Test Product 1')
				&& $('div.slick-cell.l9.r9 > div').text().includes(5), "Stock ledger entry correct");
		},
		() => done()
	]);
});
