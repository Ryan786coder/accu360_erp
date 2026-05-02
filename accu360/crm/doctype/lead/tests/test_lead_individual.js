QUnit.module("sales");

QUnit.test("test: lead", function (assert) {
	assert.expect(4);
	let done = assert.async();
	let lead_name = daffy.utils.get_random(10);
	daffy.run_serially([
		// test lead creation
		() => daffy.set_route("List", "Lead"),
		() => daffy.new_doc("Lead"),
		() => daffy.timeout(1),
		() => cur_frm.set_value("lead_name", lead_name),
		() => cur_frm.save(),
		() => daffy.timeout(1),
		() => {
			assert.ok(cur_frm.doc.lead_name.includes(lead_name),
				'name correctly set');
			daffy.lead_name = cur_frm.doc.name;
		},
		// create address and contact
		() => daffy.click_link('Address & Contact'),
		() => daffy.click_button('New Address'),
		() => daffy.timeout(1),
		() => daffy.set_control('address_line1', 'Gateway'),
		() => daffy.set_control('city', 'Mumbai'),
		() => cur_frm.save(),
		() => daffy.timeout(3),
		() => assert.equal(daffy.get_route()[1], 'Lead',
			'back to lead form'),
		() => daffy.click_link('Address & Contact'),
		() => assert.ok($('.address-box').text().includes('Mumbai'),
			'city is seen in address box'),

		// make opportunity
		() => daffy.click_button('Make'),
		() => daffy.click_link('Opportunity'),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.lead, daffy.lead_name,
			'lead name correctly mapped'),

		() => done()
	]);
});
