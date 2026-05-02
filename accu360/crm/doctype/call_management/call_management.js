// Copyright (c) 2021, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Call Management', {
	// refresh: function(frm) {

	// }

	after_save: function(frm){

		 daffy.call({
		 	doc: frm.doc,		 	
        	 	method: "add_calendar_event",
       		 	callback: function(r) {}
    		 });

	}
});
