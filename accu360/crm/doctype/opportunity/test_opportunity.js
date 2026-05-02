QUnit.test("test: opportunity", function (assert) {
	assert.expect(8);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.set_route('List', 'Opportunity'),
		() => daffy.timeout(1),
		() => daffy.click_button('New'),
		() => daffy.timeout(1),
		() => cur_frm.set_value('opportunity_from', 'Customer'),
		() => cur_frm.set_value('customer', 'Test Customer 1'),

		// check items
		() => cur_frm.set_value('with_items', 1),
		() => daffy.tests.set_grid_values(cur_frm, 'items', [
			[
				{item_code:'Test Product 1'},
				{qty: 4}
			]
		]),
		() => cur_frm.save(),
		() => daffy.timeout(1),
		() => {
			assert.notOk(cur_frm.is_new(), 'saved');
			daffy.opportunity_name = cur_frm.doc.name;
		},

		// close and re-open
		() => daffy.click_button('Close'),
		() => daffy.timeout(1),
		() => assert.equal(cur_frm.doc.status, 'Closed',
			'closed'),

		() => daffy.click_button('Reopen'),
		() => assert.equal(cur_frm.doc.status, 'Open',
			'reopened'),
		() => daffy.timeout(1),

		// make quotation
		() => daffy.click_button('Make'),
		() => daffy.click_link('Quotation', 1),
		() => daffy.timeout(2),
		() => {
			assert.equal(daffy.get_route()[1], 'Quotation',
				'made quotation');
			assert.equal(cur_frm.doc.customer, 'Test Customer 1',
				'customer set in quotation');
			assert.equal(cur_frm.doc.items[0].item_code, 'Test Product 1',
				'item set in quotation');
			assert.equal(cur_frm.doc.items[0].qty, 4,
				'qty set in quotation');
			assert.equal(cur_frm.doc.items[0].prevdoc_docname, daffy.opportunity_name,
				'opportunity set in quotation');
		},
		() => done()
	]);
});
