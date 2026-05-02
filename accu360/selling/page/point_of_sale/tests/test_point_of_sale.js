QUnit.test("test:Point of Sales", function(assert) {
	assert.expect(1);
	let done = assert.async();

	daffy.run_serially([
		() => daffy.set_route('point-of-sale'),
		() => daffy.timeout(3),
		() => daffy.set_control('customer', 'Test Customer 1'),
		() => daffy.timeout(0.2),
		() => cur_frm.set_value('customer', 'Test Customer 1'),
		() => daffy.timeout(2),
		() => daffy.click_link('Test Product 2'),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.cart-items [data-item-code="Test Product 2"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.number-pad [data-value="Rate"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.number-pad [data-value="2"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.number-pad [data-value="5"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.number-pad [data-value="0"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.number-pad [data-value="Pay"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.daffy-control [data-value="4"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.daffy-control [data-value="5"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_element(`.daffy-control [data-value="0"]`),
		() => daffy.timeout(0.2),
		() => daffy.click_button('Submit'),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(3),
		() => assert.ok(cur_frm.doc.docstatus==1, "Sales invoice created successfully"),
		() => done()
	]);
});