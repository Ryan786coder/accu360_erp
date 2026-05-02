QUnit.module('Account');

QUnit.test("test Bank Reconciliation", function(assert) {
	assert.expect(0);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.set_route('Form', 'Bank Reconciliation'),
		() => cur_frm.set_value('bank_account','Cash - FT'),
		() => daffy.click_button('Get Payment Entries'),
		() => {
			for(var i=0;i<=cur_frm.doc.payment_entries.length-1;i++){
				cur_frm.doc.payment_entries[i].clearance_date = daffy.datetime.add_days(daffy.datetime.now_date(), 2);
			}
		},
		() => {cur_frm.refresh_fields('payment_entries');},
		() => daffy.click_button('Update Clearance Date'),
		() => daffy.timeout(0.5),
		() => daffy.click_button('Close'),
		() => done()
	]);
});

