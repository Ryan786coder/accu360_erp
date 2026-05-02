// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Products Settings', {
	refresh: function(frm) {
		daffy.model.with_doctype('Item', () => {
			const item_meta = daffy.get_meta('Item');

			const valid_fields = item_meta.fields.filter(
				df => ['Link', 'Table MultiSelect'].includes(df.fieldtype) && !df.hidden
			).map(df => ({ label: df.label, value: df.fieldname }));

			const field = daffy.meta.get_docfield("Website Filter Field", "fieldname", frm.docname);
			field.fieldtype = 'Select';
			field.options = valid_fields;
			frm.fields_dict.filter_fields.grid.refresh();
		});
	}
});
