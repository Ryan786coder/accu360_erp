// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Branch Settings', {
	onload: function(frm) {
		frm.events.get_doc_and_prefix(frm);
	},
	get_doc_and_prefix: function(frm) {
		daffy.call({
			method: "get_transactions",
			doc: frm.doc,
			callback: function(r) {
				frm.set_df_property("select_doc_for_series", "options", r.message.transactions);
				frm.set_df_property("prefix", "options", r.message.prefixes);
			}
		});
	},
	select_doc_for_series: function(frm) {
		daffy.call({
			method: "get_options",
			doc: frm.doc,
			callback: function(r) {
				var df = daffy.meta.get_docfield("Branch Settings Item","series", frm.doc.name);
				df.options = r.message;
				frm.refresh();
			}
		});
	}
});
