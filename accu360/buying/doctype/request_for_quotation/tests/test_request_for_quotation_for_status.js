QUnit.module('buying');

QUnit.test("Test: Request for Quotation", function (assert) {
	assert.expect(5);
	let done = assert.async();
	let rfq_name = "";

	daffy.run_serially([
		// Go to RFQ list
		() => daffy.set_route("List", "Request for Quotation"),
		// Create a new RFQ
		() => daffy.new_doc("Request for Quotation"),
		() => daffy.timeout(1),
		() => cur_frm.set_value("transaction_date", "04-04-2017"),
		() => cur_frm.set_value("company", "For Testing"),
		// Add Suppliers
		() => {
			cur_frm.fields_dict.suppliers.grid.grid_rows[0].toggle_view();
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.fields_dict.suppliers.grid.grid_rows[0].doc.supplier = "_Test Supplier";
			daffy.click_check('Send Email');
			cur_frm.cur_grid.frm.script_manager.trigger('supplier');
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.cur_grid.toggle_view();
		},
		() => daffy.timeout(1),
		() => daffy.click_button('Add Row',0),
		() => daffy.timeout(1),
		() => {
			cur_frm.fields_dict.suppliers.grid.grid_rows[1].toggle_view();
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.fields_dict.suppliers.grid.grid_rows[1].doc.supplier = "_Test Supplier 1";
			daffy.click_check('Send Email');
			cur_frm.cur_grid.frm.script_manager.trigger('supplier');
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.cur_grid.toggle_view();
		},
		() => daffy.timeout(1),
		// Add Item
		() => {
			cur_frm.fields_dict.items.grid.grid_rows[0].toggle_view();
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.fields_dict.items.grid.grid_rows[0].doc.item_code = "_Test Item";
			daffy.set_control('item_code',"_Test Item");
			daffy.set_control('qty',5);
			daffy.set_control('schedule_date', "05-05-2017");
			cur_frm.cur_grid.frm.script_manager.trigger('supplier');
		},
		() => daffy.timeout(2),
		() => {
			cur_frm.cur_grid.toggle_view();
		},
		() => daffy.timeout(2),
		() => {
			cur_frm.fields_dict.items.grid.grid_rows[0].doc.warehouse = "_Test Warehouse - FT";
		},
		() => daffy.click_button('Save'),
		() => daffy.timeout(1),
		() => daffy.click_button('Submit'),
		() => daffy.timeout(1),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(1),
		() => daffy.click_button('Menu'),
		() => daffy.timeout(1),
		() => daffy.click_link('Reload'),
		() => daffy.timeout(1),
		() => {
			assert.equal(cur_frm.doc.docstatus, 1);
			rfq_name = cur_frm.doc.name;
			assert.ok(cur_frm.fields_dict.suppliers.grid.grid_rows[0].doc.quote_status == "Pending");
			assert.ok(cur_frm.fields_dict.suppliers.grid.grid_rows[1].doc.quote_status == "Pending");
		},
		() => {
			cur_frm.fields_dict.suppliers.grid.grid_rows[0].toggle_view();
		},
		() => daffy.timeout(1),
		() => {
			daffy.click_check('No Quote');
		},
		() => daffy.timeout(1),
		() => {
			cur_frm.cur_grid.toggle_view();
		},
		() => daffy.click_button('Update'),
		() => daffy.timeout(1),

		() => daffy.click_button('Supplier Quotation'),
		() => daffy.timeout(1),
		() => daffy.click_link('Make'),
		() => daffy.timeout(1),
		() => {
			daffy.set_control('supplier',"_Test Supplier 1");
		},
		() => daffy.timeout(1),
		() => daffy.click_button('Make Supplier Quotation'),
		() => daffy.timeout(1),
		() => cur_frm.set_value("company", "For Testing"),
		() => cur_frm.fields_dict.items.grid.grid_rows[0].doc.rate = 4.99,
		() => daffy.timeout(1),
		() => daffy.click_button('Save'),
		() => daffy.timeout(1),
		() => daffy.click_button('Submit'),
		() => daffy.timeout(1),
		() => daffy.click_button('Yes'),
		() => daffy.timeout(1),
		() => daffy.set_route("List", "Request for Quotation"),
		() => daffy.timeout(2),
		() => daffy.set_route("List", "Request for Quotation"),
		() => daffy.timeout(2),
		() => daffy.click_link(rfq_name),
		() => daffy.timeout(1),
		() => daffy.click_button('Menu'),
		() => daffy.timeout(1),
		() => daffy.click_link('Reload'),
		() => daffy.timeout(1),
		() => {
			assert.ok(cur_frm.fields_dict.suppliers.grid.grid_rows[1].doc.quote_status == "Received");
			assert.ok(cur_frm.fields_dict.suppliers.grid.grid_rows[0].doc.no_quote == 1);
		},
		() => done()
	]);
});