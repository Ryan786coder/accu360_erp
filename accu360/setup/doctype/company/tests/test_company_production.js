QUnit.test("Test: Company", function (assert) {
	assert.expect(0);

	let done = assert.async();

	daffy.run_serially([
		// Added company for Work Order testing
		() => daffy.set_route("List", "Company"),
		() => daffy.new_doc("Company"),
		() => daffy.timeout(1),
		() => cur_frm.set_value("company_name", "For Testing"),
		() => cur_frm.set_value("abbr", "RB"),
		() => cur_frm.set_value("default_currency", "INR"),
		() => cur_frm.save(),
		() => daffy.timeout(1),

		() => done()
	]);
});