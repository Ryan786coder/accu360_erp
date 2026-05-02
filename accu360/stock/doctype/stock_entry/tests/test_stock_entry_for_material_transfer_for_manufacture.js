QUnit.module('Stock');

QUnit.test("test material Transfer to manufacture", function(assert) {
	assert.expect(3);
	let done = assert.async();
	daffy.run_serially([
		() => {
			return daffy.tests.make('Stock Entry', [
				{purpose:'Material Transfer for Manufacture'},
				{from_warehouse:'Stores - '+daffy.get_abbr(daffy.defaults.get_default('Company'))},
				{to_warehouse:'Work In Progress - '+daffy.get_abbr(daffy.defaults.get_default('Company'))},
				{items: [
					[
						{'item_code': 'Test Product 1'},
						{'qty': 1},
					]
				]},
			]);
		},
		() => cur_frm.save(),
		() => daffy.click_button('Update Rate and Availability'),
		() => {
			// get_item_details
			assert.ok(cur_frm.doc.items[0].item_name=='Test Product 1', "Item name correct");
			assert.ok(cur_frm.doc.total_outgoing_value==100, " Outgoing Value correct");
			assert.ok(cur_frm.doc.total_incoming_value==100, " Incoming Value correct");
		},
		() => daffy.tests.click_button('Submit'),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(0.3),
		() => done()
	]);
});

