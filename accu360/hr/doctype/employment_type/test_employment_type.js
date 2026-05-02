QUnit.module('hr');

QUnit.test("Test: Employment type [HR]", function (assert) {
	assert.expect(1);
	let done = assert.async();

	daffy.run_serially([
		// test employment type creation
		() => daffy.set_route("List", "Employment Type", "List"),
		() => daffy.new_doc("Employment Type"),
		() => daffy.timeout(1),
		() => daffy.quick_entry.dialog.$wrapper.find('.edit-full').click(),
		() => daffy.timeout(1),
		() => cur_frm.set_value("employee_type_name", "Test Employment type"),
		// save form
		() => cur_frm.save(),
		() => daffy.timeout(1),
		() => assert.equal("Test Employment type", cur_frm.doc.employee_type_name,
			'name of employment type correctly saved'),
		() => done()
	]);
});