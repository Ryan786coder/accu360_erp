// Copyright (c) 2021, NanoInformatics PVT LTD Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Fee Category', {
	refresh: function(frm) {

	},
    validate: function(frm) {
        if (!frm.doc.income_account) {
            msgprint("Please set Income Account in Item Master");
            validate == false;
        }

         if (!frm.doc.expense_account) {
            msgprint("Please set Expense Account in Item Master");
            validate == false;
        }
    }
});

cur_frm.add_fetch('item_code','income_account','income_account');
cur_frm.add_fetch('item_code','expense_account','expense_account');
cur_frm.add_fetch('item_code','item_name','item_name');

cur_frm.set_query("item_code", function() {
           return {
               "filters": {
                   "service_item": 1
               }
           };
       });
