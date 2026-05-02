// Education Assessment module
QUnit.module('education');

QUnit.test('Test: Assessment Group', function(assert){
	assert.expect(4);
	let done = assert.async();

	daffy.run_serially([
		() => daffy.set_route('Tree', 'Assessment Group'),

		// Checking adding child without selecting any Node
		() => daffy.tests.click_button('New'),
		() => daffy.timeout(0.2),
		() => {assert.equal($(`.msgprint`).text(), "Select a group node first.", "Error message success");},
		() => daffy.tests.click_button('Close'),
		() => daffy.timeout(0.2),

		// Creating child nodes
		() => daffy.tests.click_link('All Assessment Groups'),
		() => daffy.map_group.make('Assessment-group-1'),
		() => daffy.map_group.make('Assessment-group-4', "All Assessment Groups", 1),
		() => daffy.tests.click_link('Assessment-group-4'),
		() => daffy.map_group.make('Assessment-group-5', "Assessment-group-3", 0),

		// Checking Edit button
		() => daffy.timeout(0.5),
		() => daffy.tests.click_link('Assessment-group-1'),
		() => daffy.tests.click_button('Edit'),
		() => daffy.timeout(0.5),
		() => {assert.deepEqual(daffy.get_route(), ["Form", "Assessment Group", "Assessment-group-1"], "Edit route checks");},

		// Deleting child Node
		() => daffy.set_route('Tree', 'Assessment Group'),
		() => daffy.timeout(0.5),
		() => daffy.tests.click_link('Assessment-group-1'),
		() => daffy.tests.click_button('Delete'),
		() => daffy.timeout(0.5),
		() => daffy.tests.click_button('Yes'),

		// Checking Collapse and Expand button
		() => daffy.timeout(2),
		() => daffy.tests.click_link('Assessment-group-4'),
		() => daffy.click_button('Collapse'),
		() => daffy.tests.click_link('All Assessment Groups'),
		() => daffy.click_button('Collapse'),
		() => {assert.ok($('.opened').size() == 0, 'Collapsed');},
		() => daffy.click_button('Expand'),
		() => {assert.ok($('.opened').size() > 0, 'Expanded');},

		() => done()
	]);
});

daffy.map_group = {
	make:function(assessment_group_name, parent_assessment_group = 'All Assessment Groups', is_group = 0){
		return daffy.run_serially([
			() => daffy.click_button('Add Child'),
			() => daffy.timeout(0.2),
			() => cur_dialog.set_value('is_group', is_group),
			() => cur_dialog.set_value('assessment_group_name', assessment_group_name),
			() => cur_dialog.set_value('parent_assessment_group', parent_assessment_group),
			() => daffy.click_button('Create New'),
		]);
	}
};