// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.provide("accu360.crop");

daffy.ui.form.on('Crop', {
	refresh: (frm) => {
		frm.fields_dict.materials_required.grid.set_column_disp('bom_no', false);
	}
});

daffy.ui.form.on("BOM Item", {
	item_code: (frm, cdt, cdn) => {
		accu360.crop.update_item_rate_uom(frm, cdt, cdn);
	},
	qty: (frm, cdt, cdn) => {
		accu360.crop.update_item_qty_amount(frm, cdt, cdn);
	},
	rate: (frm, cdt, cdn) => {
		accu360.crop.update_item_qty_amount(frm, cdt, cdn);
	}
});

accu360.crop.update_item_rate_uom = function(frm, cdt, cdn) {
	let material_list = ['materials_required', 'produce', 'byproducts'];
	material_list.forEach((material) => {
		frm.doc[material].forEach((item, index) => {
			if (item.name == cdn && item.item_code){
				daffy.call({
					method:'accu360.agriculture.doctype.crop.crop.get_item_details',
					args: {
						item_code: item.item_code
					},
					callback: (r) => {
						daffy.model.set_value('BOM Item', item.name, 'uom', r.message.uom);
						daffy.model.set_value('BOM Item', item.name, 'rate', r.message.rate);
					}
				});
			}
		});
	});
};

accu360.crop.update_item_qty_amount = function(frm, cdt, cdn) {
	let material_list = ['materials_required', 'produce', 'byproducts'];
	material_list.forEach((material) => {
		frm.doc[material].forEach((item, index) => {
			if (item.name == cdn){
				if (!daffy.model.get_value('BOM Item', item.name, 'qty'))
					daffy.model.set_value('BOM Item', item.name, 'qty', 1);
				daffy.model.set_value('BOM Item', item.name, 'amount', item.qty * item.rate);
			}
		});
	});
};