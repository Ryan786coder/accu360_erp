QUnit.module('hr');

QUnit.test("Test: Branch [HR]", function (assert) {
	assert.expect(1);
	let done = assert.async();

	daffy.run_serially([
		// test branch creation
		() => daffy.set_route("List", "Branch", "List"),
		() => daffy.new_doc("Branch"),
		() => daffy.timeout(1),
		() => daffy.quick_entry.dialog.$wrapper.find('.edit-full').click(),
		() => daffy.timeout(1),
		() => cur_frm.set_value("branch", "Test Branch"),

		// save form
		() => cur_frm.save(),
		() => daffy.timeout(1),
		() => assert.equal("Test Branch", cur_frm.doc.branch,
			'name of branch correctly saved'),
		() => done()
	]);
});