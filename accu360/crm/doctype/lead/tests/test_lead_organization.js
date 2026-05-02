QUnit.module("sales");

QUnit.test("test: lead", function (assert) {
	assert.expect(5);
	let done = assert.async();
	let lead_name = daffy.utils.get_random(10);
	daffy.run_serially([
		// test lead creation
		() => daffy.set_route("List", "Lead"),
		() => daffy.new_doc("Lead"),
		() => daffy.timeout(1),
		() => cur_frm.set_value("organization_lead", "1"),
		() => cur_frm.set_value("company_name", lead_name),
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

		() => daffy.click_button('New Contact'),
		() => daffy.timeout(1),
		() => daffy.set_control('first_name', 'John'),
		() => daffy.set_control('last_name', 'Doe'),
		() => cur_frm.save(),
		() => daffy.timeout(3),
		() => daffy.set_route('Form', 'Lead', cur_frm.doc.links[0].link_name),
		() => daffy.timeout(1),
		() => daffy.click_link('Address & Contact'),
		() => assert.ok($('.address-box').text().includes('John'),
			'contact is seen in contact box'),

		// make customer
		() => daffy.click_button('Make'),
		() => daffy.click_link('Customer'),
		() => daffy.timeout(2),
		() => assert.equal(cur_frm.doc.lead_name, daffy.lead_name,
			'lead name correctly mapped'),

		() => done()
	]);
});
