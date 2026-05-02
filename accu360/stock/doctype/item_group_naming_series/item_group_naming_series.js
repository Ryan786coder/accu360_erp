// Copyright (c) 2021, NanoInformatics and contributors
// For license information, please see license.txt

daffy.ui.form.on('Item Group Naming Series', {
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
				var df = daffy.meta.get_docfield("Item Group Naming Series Item","series", frm.doc.name);
				df.options = r.message;
				frm.refresh();
			}
		});
	}

	
});

daffy.ui.form.on('Item Group Naming Series Item', {
	series: function(frm, cdt, cdn) {
		daffy.call({
			method: "get_options",
			doc: frm.doc,
			callback: function(r) {
				var df = daffy.meta.get_docfield("Item Group Naming Series Item","series", frm.doc.name);
				df.options = r.message;
				frm.refresh();
			}
		});

},
	items_add: function(frm) {
		daffy.call({
			method: "get_options",
			doc: frm.doc,
			callback: function(r) {
				var df = daffy.meta.get_docfield("Item Group Naming Series Item","series", frm.doc.name);
				df.options = r.message;
				frm.refresh();
			}
		});
}
});
