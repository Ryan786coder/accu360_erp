// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Sub Item', {
	 onload: function(frm) {

	 	daffy.call({
    	method: 'daffy.client.get_value',
    	args: {
        'doctype': 'Asset',
        'filters': {'name': frm.doc.asset_name},
        'fieldname': [
            'asset_name'
        ]
    },
    callback: function(r) {
        if (r) {
           frm.set_value("asset_description",r.message.asset_name);
        }
    }
});

	 }
});

daffy.ui.form.on("Sub Item", "refresh", function(frm) {
    frm.fields_dict['sub_item_details'].grid.get_field('item_name').get_query = function(doc, cdt, cdn) {
        var child = locals[cdt][cdn];
        //console.log(child);
        return {    
            filters:[
                ['is_sub_item', '=', 1]
            ]
        }
    }
});

cur_frm.add_fetch('item_name','item_name','item_description');
cur_frm.add_fetch('item_name','technical_details','technical_details');
cur_frm.add_fetch('item_name','model','model');
cur_frm.add_fetch('item_name','make','make');
cur_frm.add_fetch('item_name','capacity','capacity');
cur_frm.add_fetch('item_name','drawing_details','drawing_details');
