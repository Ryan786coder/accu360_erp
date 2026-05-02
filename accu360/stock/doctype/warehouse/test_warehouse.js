QUnit.test("test: warehouse", function (assert) {
	assert.expect(0);
	let done = assert.async();

	daffy.run_serially([
		// test warehouse creation
		() => daffy.set_route("List", "Warehouse"),

		// Create a Laptop Scrap Warehouse
		() => daffy.tests.make(
			"Warehouse", [
				{warehouse_name: "Laptop Scrap Warehouse"},
				{company: "For Testing"}
			]
		),

		() => done()
	]);
});