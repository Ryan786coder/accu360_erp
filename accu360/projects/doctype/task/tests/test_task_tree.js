/* eslint-disable */
// rename this file from _test_[name] to test_[name] to activate
// and remove above this line

QUnit.test("test: Task Tree", function (assert) {
	let done = assert.async();

	// number of asserts
	assert.expect(4);

	daffy.run_serially([
		// insert a new Task
		() => daffy.set_route('Tree', 'Task'),
		() => daffy.timeout(0.5),

		// Checking adding child without selecting any Node
		() => daffy.tests.click_button('New'),
		() => daffy.timeout(0.5),
		() => {assert.equal($(`.msgprint`).text(), "Select a group node first.", "Error message success");},
		() => daffy.tests.click_button('Close'),
		() => daffy.timeout(0.5),

		// Creating child nodes
		() => daffy.tests.click_link('All Tasks'),
		() => daffy.map_group.make('Test-1'),
		() => daffy.map_group.make('Test-3', 1),
		() => daffy.timeout(1),
		() => daffy.tests.click_link('Test-3'),
		() => daffy.map_group.make('Test-4', 0),

		// Checking Edit button
		() => daffy.timeout(0.5),
		() => daffy.tests.click_link('Test-1'),
		() => daffy.tests.click_button('Edit'),
		() => daffy.timeout(1),
		() => daffy.db.get_value('Task', {'subject': 'Test-1'}, 'name'),
		(task) => {assert.deepEqual(daffy.get_route(), ["Form", "Task", task.message.name], "Edit route checks");},

		// Deleting child Node
		() => daffy.set_route('Tree', 'Task'),
		() => daffy.timeout(0.5),
		() => daffy.tests.click_link('Test-1'),
		() => daffy.tests.click_button('Delete'),
		() => daffy.timeout(0.5),
		() => daffy.tests.click_button('Yes'),

		// Deleting Group Node that has child nodes in it
		() => daffy.timeout(0.5),
		() => daffy.tests.click_link('Test-3'),
		() => daffy.tests.click_button('Delete'),
		() => daffy.timeout(0.5),
		() => daffy.tests.click_button('Yes'),
		() => daffy.timeout(1),
		() => {assert.equal(cur_dialog.title, 'Message', 'Error thrown correctly');},
		() => daffy.tests.click_button('Close'),

		// Add multiple child tasks
		() => daffy.tests.click_link('Test-3'),
		() => daffy.timeout(0.5),
		() => daffy.click_button('Add Multiple'),
		() => daffy.timeout(1),
		() => cur_dialog.set_value('tasks', 'Test-6\nTest-7'),
		() => daffy.timeout(0.5),
		() => daffy.click_button('Submit'),
		() => daffy.timeout(2),
		() => daffy.click_button('Expand All'),
		() => daffy.timeout(1),
		() => {
			let count = $(`a:contains("Test-6"):visible`).length + $(`a:contains("Test-7"):visible`).length;
			assert.equal(count, 2, "Multiple Tasks added successfully");
		},

		() => done()
	]);
});

daffy.map_group = {
	make:function(subject, is_group = 0){
		return daffy.run_serially([
			() => daffy.click_button('Add Child'),
			() => daffy.timeout(1),
			() => cur_dialog.set_value('is_group', is_group),
			() => cur_dialog.set_value('subject', subject),
			() => daffy.click_button('Create New'),
			() => daffy.timeout(1.5)
		]);
	}
};
