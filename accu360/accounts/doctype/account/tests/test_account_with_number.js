QUnit.module('accounts');

QUnit.test("test account with number", function(assert) {
	assert.expect(7);
	let done = assert.async();
	daffy.run_serially([
		() => daffy.set_route('Tree', 'Account'),
		() => daffy.click_link('Income'),
		() => daffy.click_button('Add Child'),
		() => daffy.timeout(.5),
		() => {
			cur_dialog.fields_dict.account_name.$input.val("Test Income");
			cur_dialog.fields_dict.account_number.$input.val("4010");
		},
		() => daffy.click_button('Create New'),
		() => daffy.timeout(1),
		() => {
			assert.ok($('a:contains("4010 - Test Income"):visible').length!=0, "Account created with number");
		},
		() => daffy.click_link('4010 - Test Income'),
		() => daffy.click_button('Edit'),
		() => daffy.timeout(.5),
		() => daffy.click_button('Update Account Number'),
		() => daffy.timeout(.5),
		() => {
			cur_dialog.fields_dict.account_number.$input.val("4020");
		},
		() => daffy.timeout(1),
		() => cur_dialog.primary_action(),
		() => daffy.timeout(1),
		() => cur_frm.refresh_fields(),
		() => daffy.timeout(.5),
		() => {
			var abbr = daffy.get_abbr(daffy.defaults.get_default("Company"));
			var new_account = "4020 - Test Income - " + abbr;
			assert.ok(cur_frm.doc.name==new_account, "Account renamed");
			assert.ok(cur_frm.doc.account_name=="Test Income", "account name remained same");
			assert.ok(cur_frm.doc.account_number=="4020", "Account number updated to 4020");
		},
		() => daffy.timeout(1),
		() => daffy.click_button('Menu'),
		() => daffy.click_link('Rename'),
		() => daffy.timeout(.5),
		() => {
			cur_dialog.fields_dict.new_name.$input.val("4030 - Test Income");
		},
		() => daffy.timeout(.5),
		() => daffy.click_button("Rename"),
		() => daffy.timeout(2),
		() => {
			assert.ok(cur_frm.doc.account_name=="Test Income", "account name remained same");
			assert.ok(cur_frm.doc.account_number=="4030", "Account number updated to 4030");
		},
		() => daffy.timeout(.5),
		() => daffy.click_button('Chart of Accounts'),
		() => daffy.timeout(.5),
		() => daffy.click_button('Menu'),
		() => daffy.click_link('Refresh'),
		() => daffy.click_button('Expand All'),
		() => daffy.click_link('4030 - Test Income'),
		() => daffy.click_button('Delete'),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(.5),
		() => {
			assert.ok($('a:contains("4030 - Test Account"):visible').length==0, "Account deleted");
		},
		() => done()
	]);
});
