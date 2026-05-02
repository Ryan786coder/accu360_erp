// Copyright (c) 2022, Nano Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Gate Pass', {
	onload: function(frm) {
		if(frm.doc.category && !frm.doc.gate){
			let d = new daffy.ui.Dialog({
    				title: 'Select Gate',
    				fields: [{
            					label: 'Gate',
            					fieldname: 'gate',
            					fieldtype: 'Link',
            					options: 'Gate',
            					filters    : {"docstatus":1},
								reqd: 1
        				}],
    				primary_action_label: 'Submit',
    				primary_action(values) {
    					frm.set_value("gate",values.gate);
    					frm.refresh_field("gate");
 						frm.save();
        				d.hide();
    				}
			});
			d.show();
		}
	},
	after_save: function(frm) {
		if(frm.doc.start_flag==1 && frm.doc.start_flag!=2){
			location.reload();
		}
	},
	refresh: function(frm) {
		if(frm.doc.category && !frm.doc.start_flag){
		 frm.add_custom_button(__("Select Gate"), function() {
		  	let d = new daffy.ui.Dialog({
    				title: 'Select Gate',
    				fields: [{
            					label: 'Gate',
            					fieldname: 'gate',
            					fieldtype: 'Link',
            					options: 'Gate',
            					filters    : {"docstatus":1},
								reqd: 1
        				}],
    				primary_action_label: 'Submit',
    				primary_action(values) {
    					frm.set_value("gate",values.gate);
    					frm.refresh_field("gate");
    					frm.save();
        				d.hide();
    				}
			});
			d.show();

		  }).addClass("btn-primary");
		}
		if(frm.doc.category && frm.doc.gate && !frm.doc.start_flag){
			frm.add_custom_button(__("Start"), function() {
				frm.set_value("start_flag",1);

				if(frm.doc.docstatus==0){
					if(frm.doc.category=="Visitor Pass" || frm.doc.category=="Vehicle Parking" ||
						frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Returnable" && frm.doc.sub_type_1=="Inward Returnable"){
						frm.set_value('in',daffy.datetime.now_datetime());
						frm.refresh_field('in');
					}
					if(frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Returnable" && frm.doc.sub_type_1=="Outward Returnable" ||
						frm.doc.category=="Employee Pass"){
						frm.set_value('out_2',daffy.datetime.now_datetime());
						frm.refresh_field('out_2');
					}
					if(frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Non-Returnable" && frm.doc.sub_type_2=="Inward Non-Returnable"){
						frm.set_value('non_d_in',daffy.datetime.now_datetime());
						frm.refresh_field('non_d_in');
					}
					if(frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Non-Returnable" && frm.doc.sub_type_2=="Outward Non-Returnable"){
						frm.set_value('non_d_out',daffy.datetime.now_datetime());
						frm.refresh_field('non_d_out');
				}

			}

				frm.save();
				//location.reload();
			});
		}	
		if(frm.doc.start_flag=="1"){
			frm.add_custom_button(__("Finish"), function() {
				frm.set_value("start_flag",2);
				frm.set_value('gate_status','Completed');
				frm.refresh_field('gate_status');
				if(frm.doc.category=="Visitor Pass" || frm.doc.category=="Vehicle Parking" ||
					frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Returnable" && frm.doc.sub_type_1=="Inward Returnable"){
						frm.set_value('out',daffy.datetime.now_datetime());
						frm.refresh_field('out');
				}
				if(frm.doc.category=="Item/Asset Movement" && frm.doc.type=="Returnable" && frm.doc.sub_type_1=="Outward Returnable" ||
					frm.doc.category=="Employee Pass"){
						frm.set_value('in_2',daffy.datetime.now_datetime());
						frm.refresh_field('in_2');
				}
				frm.save('Submit');
			});
		}

		frm.set_df_property("category", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("type", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("sub_type_1", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("sub_type_2", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("employee_link", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("name1", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("contact_number", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("number_of_persons", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("purpose", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("whom_to_meet", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("belongings", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("vehicle_registration_number", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("type_of_vehicle", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("source", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("reference_doc", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("due_date", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("item_details", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("destination", "read_only", !frm.doc.start_flag  ? 0 : 1);
		frm.set_df_property("scan_barcode", "read_only", !frm.doc.start_flag  ? 0 : 1);
		frm.set_df_property("item_details_2", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("security_check", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("emp_s_out", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("item_s_out", "read_only", !frm.doc.start_flag  ? 0 : 1);
		frm.set_df_property("non_in", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("non_out", "read_only", !frm.doc.start_flag ? 0 : 1);
		frm.set_df_property("item_details_check_box", "read_only", !frm.doc.start_flag ? 0 : 1);



		//Child table read only after save
		if(frm.doc.start_flag){
			var a = daffy.meta.get_docfield("Gate Pass Item 1", "item_name", cur_frm.doc.name);
			a.read_only = 1;
			var b = daffy.meta.get_docfield("Gate Pass Item 1", "quantity", cur_frm.doc.name);
			b.read_only = 1;
			var c = daffy.meta.get_docfield("Gate Pass Item 1", "uom", cur_frm.doc.name);
			c.read_only = 1;
			var d = daffy.meta.get_docfield("Gate Pass Item 1", "serial_number", cur_frm.doc.name);
			d.read_only = 1;


			var e1 = daffy.meta.get_docfield("Gate Pass Item 2", "item_code", cur_frm.doc.name);
			e1.read_only = 1;
			var e = daffy.meta.get_docfield("Gate Pass Item 2", "item_name", cur_frm.doc.name);
			e.read_only = 1;
			var f = daffy.meta.get_docfield("Gate Pass Item 2", "quantity", cur_frm.doc.name);
			f.read_only = 1;
			var g = daffy.meta.get_docfield("Gate Pass Item 2", "uom", cur_frm.doc.name);
			g.read_only = 1;
			var h = daffy.meta.get_docfield("Gate Pass Item 2", "serial_number", cur_frm.doc.name);
			h.read_only = 1;
		}

		if(frm.doc.employee){
			frm.set_value("category","Employee Pass");
			frm.refresh_field("category");
		}

		//Display fields after save
	
		frm.toggle_display("purpose_fulfilled",frm.doc.start_flag);
		frm.toggle_display("gate_status",!frm.doc.__islocal);
		frm.toggle_display("emp_s_in",frm.doc.start_flag);
		frm.toggle_display("item_s_in",frm.doc.start_flag);
		frm.toggle_display("security_check_out",frm.doc.start_flag);


		//Disable save and submit button

		if(frm.doc.category && frm.doc.category!="Employee Pass"){
			frm.disable_save();
		}
		else{
			frm.enable_save();
		}



		frm.fields_dict['item_details_2'].grid.get_field('serial_no').get_query = function(doc, cdt, cdn) {
			var child = locals[cdt][cdn];
			return{	
				filters:[
				['item_code', '=', child.item_code]
			]
		}
	}


	},
	validate: function(frm){
		if(frm.doc.start_flag=="1"){
			frm.set_value('gate_status','In Process');
			frm.refresh_field('gate_status');
		}
		else if(frm.doc.start_flag=="2"){
			frm.set_value('gate_status','Completed');
			frm.refresh_field('gate_status');
		}
		else {
			frm.set_value('gate_status','Pending');
			frm.refresh_field('gate_status');
		}

		if(frm.doc.customer)
		{
						
				daffy.call({
						doc: frm.doc,
						method: "get_customer_contact",
						callback: function(r) {
							if(r.message){ frm.refresh_field("contact_number");}
					
						}
					});	
			

	  }

		
	},
	before_submit: function(frm){
			frm.set_value('gate_status','Completed');
			frm.refresh_field('gate_status');
	}
});

daffy.ui.form.on("Gate Pass","scan_barcode",function(frm){
        	if(frm.doc.scan_barcode){
        		return daffy.call({
        			method: 'daffy.client.get_value',
    				args: {
        				'doctype': 'Item',
     				    'filters': {'barcode_custom': frm.doc.scan_barcode},
     				    'fieldname':['item_code','item_name','stock_uom','barcode_custom','has_serial_no']
    			},
        			callback: function(r) {
        			    if(frm.doc.scan_barcode==r.message.barcode_custom){
        			    var row = frm.add_child("item_details_2");
        				row.item_code = r.message.item_code;
        				row.item_name = r.message.item_name;
        				row.uom = r.message.stock_uom;
        				row.has_serial = r.message.has_serial_no;
        				row.barcode = r.message.barcode_custom;
        				refresh_field("item_details_2");
        			    }
        			    else{
        			        msgprint("Barcode does not exist");
        			    }
			            
			        }
        		})
        	}
        });



        
daffy.ui.form.on('Gate Pass',  'scan_barcode',  function(frm) {
    if (frm.doc.scan_barcode) {
        frm.set_value("scan_barcode","");
        
    } 
});


daffy.ui.form.on('Gate Pass Item 2', {
    item_code:function(frm, cdt, cdn){
		var d = locals[cdt][cdn];

		if(d.has_serial=="0" && d.item_code){
		daffy.call({
			method: "accu360.gp.doctype.gate_pass.gate_pass.check_pending_docs_",
			args: {"item_code": d.item_code, "has_serial": d.has_serial},
			callback: function(r) {
					msgprint("Item: "+r.message.item_code+" exist in another Gate Pass still not Completed");
					daffy.model.set_value(d.doctype, d.name, "barcode","");
					daffy.model.set_value(d.doctype, d.name, "item_code","");
					daffy.model.set_value(d.doctype, d.name, "item_name","");
					daffy.model.set_value(d.doctype, d.name, "quantity","");
					daffy.model.set_value(d.doctype, d.name, "uom","");
					daffy.model.set_value(d.doctype, d.name, "serial_number","");
			}
		});	
		}

		///serial selector pop up trigger

		if(d.item_code) {
			var args = {
				'item_code': d.item_code,
				'warehouse': cstr(d.warehouse)
			};

		daffy.call({
			doc: frm.doc,
			method: "get_item_details",
			args: args,
			callback: function(r) {
				if(r.message) {
					var d = locals[cdt][cdn];
					$.each(r.message, function(k, v) {
						d[k] = v;

					});
					refresh_field("items");
					if(d.has_batch_no || d.has_serial_no)
					{
					   accu360.stock.select_batch_and_serial_no(frm, d);
					}
				}
			}
		});
	
		}

		},

	serial_no_button:function(frm, cdt, cdn){
		var d = locals[cdt][cdn];


		///serial selector pop up trigger

		if(d.item_code) {
			var args = {
				'item_code': d.item_code,
				'warehouse': cstr(d.warehouse)
			};

		daffy.call({
			doc: frm.doc,
			method: "get_item_details",
			args: args,
			callback: function(r) {
				if(r.message) {
					var d = locals[cdt][cdn];
					$.each(r.message, function(k, v) {
						d[k] = v;

					});
					refresh_field("items");
					if(d.has_batch_no || d.has_serial_no)
					{
					   accu360.stock.select_batch_and_serial_no(frm, d);
					}
				}
			}
		});
	
		}

		}


});


daffy.ui.form.on("Gate Pass", "validate", function(frm, cdt, cdn) { 
	var d = locals[cdt][cdn];
		//for serialized
		
		if(frm.doc.item_details_2 && frm.doc.start_flag!="2"){
			if(frm.doc.item_details_2.length > 0){
		 	daffy.call({
				method: "accu360.gp.doctype.gate_pass.gate_pass.check_pending_docs_serialized",
				args: {"items": frm.doc.item_details_2},
				callback: function(r) {
						if(r.message.message == "Error"){
							daffy.validated = false;
							msgprint("Item: "+r.message.item_code+" with Serial No: "+r.message.serial_no+" exist in another Gate Pass still not Completed")
						}

				}
		 	});	

		 }

	    }
	




});

accu360.stock.select_batch_and_serial_no = (frm, item) => {
	let get_warehouse_type_and_name = (item) => {
		let value = '';
			value = cstr(item.warehouse) || '';
			return {
				type: 'Source Warehouse',
				name: value
			};
	}
	daffy.require("assets/accu360/js/utils/serial_no_batch_selector.js", function() {
		new accu360.SerialNoBatchSelector({
			frm: frm,
			item: item,
			warehouse_details: get_warehouse_type_and_name(item),
		});

	});

}



cur_frm.add_fetch('employee_link','employee_name','employee_name');
cur_frm.add_fetch('employee_link','department','department');
cur_frm.add_fetch('employee_link','default_shift','shift');
cur_frm.add_fetch('whom_to_meet','employee_name','employee_name');
cur_frm.add_fetch('whom_to_meet','department','department');
cur_frm.add_fetch('item_code','item_name','item_name');
cur_frm.add_fetch('item_code','has_serial_no','has_serial');
cur_frm.add_fetch('item_code','stock_uom','uom');


