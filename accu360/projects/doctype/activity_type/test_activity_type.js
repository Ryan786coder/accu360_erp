QUnit.test("test: Activity Type", function (assert) {
	// number of asserts
	assert.expect(1);
	let done = assert.async();

	daffy.run_serially([
		// insert a new Activity Type
		() => daffy.set_route("List", "Activity Type", "List"),
		() => daffy.new_doc("Activity Type"),
		() => daffy.timeout(1),
		() => daffy.quick_entry.dialog.$wrapper.find('.edit-full').click(),
		() => daffy.timeout(1),
		() => cur_frm.set_value("activity_type", "Test Activity"),
		() => daffy.click_button('Save'),
		() => daffy.timeout(1),
		() => {
			assert.equal(cur_frm.doc.name,"Test Activity");
		},
		() => done()
	]);
});
