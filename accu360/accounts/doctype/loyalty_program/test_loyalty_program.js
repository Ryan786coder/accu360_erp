/* eslint-disable */
// rename this file from _test_[name] to test_[name] to activate
// and remove above this line

QUnit.test("test: Loyalty Program", function (assert) {
	let done = assert.async();

	// number of asserts
	assert.expect(1);

	daffy.run_serially([
		// insert a new Loyalty Program
		() => daffy.tests.make('Loyalty Program', [
			// values to be set
			{key: 'value'}
		]),
		() => {
			assert.equal(cur_frm.doc.key, 'value');
		},
		() => done()
	]);

});
