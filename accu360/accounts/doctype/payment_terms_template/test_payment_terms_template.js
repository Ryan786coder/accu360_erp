/* eslint-disable */
// rename this file from _test_[name] to test_[name] to activate
// and remove above this line

QUnit.test("test: Payment Terms Template", function (assert) {
	let done = assert.async();

	// number of asserts
	assert.expect(1);

	daffy.run_serially([
		// insert a new Payment Terms Template
		() => daffy.tests.make('Payment Terms Template', [
			// values to be set
			{key: 'value'}
		]),
		() => {
			assert.equal(cur_frm.doc.key, 'value');
		},
		() => done()
	]);

});
