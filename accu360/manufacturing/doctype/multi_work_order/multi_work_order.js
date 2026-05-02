daffy.ui.form.on("Multi Work Order", "refresh", function(frm) {
   
      frm.fields_dict['required_items'].grid.get_field('production_item').get_query = function(doc, cdt, cdn) {
       	   return {
		     query: "accu360.controllers.queries.item_query",
		     filters:[
		               ['is_stock_item', '=',1],
			       ['default_bom', '!=', '']
			     ]
		  }
	}

      frm.fields_dict['required_items'].grid.get_field('wip_warehouse').get_query = function(doc, cdt, cdn) {
       	   return {
		   filters: {
			        'company': frm.doc.company,
			    }
	          }
	}

      frm.fields_dict['required_items'].grid.get_field('fg_warehouse').get_query = function(doc, cdt, cdn) {
       	   return {
		   filters: {
			        'company': frm.doc.company,
				'is_group': 0
			    }
	          }
	}

      frm.fields_dict['required_items'].grid.get_field('bom_no').get_query = function(doc, cdt, cdn) {
	   var item = locals[cdt][cdn];
       	   if (item.production_item) {
		     return{
			       query: "accu360.controllers.queries.bom",
			       filters: {item: cstr(item.production_item)}
			   }
	   } else msgprint(__("Please enter Production Item first"));

      }
});

daffy.ui.form.on('Multi Work Order', {

    	before_submit: function(frm) {
		daffy.show_alert({
    				message:__('Hi, Creating work orders...'),
    				indicator:'green'
			}, 5);
	},

	on_submit: function(frm) {
		daffy.show_alert({
    				message:__('Work order creation complete !'),
    				indicator:'green'
			}, 5);
	},

	refresh: function(frm){
	     daffy.call({
		doc: frm.doc,
		method: "update_status_on_refresh",
		callback: (r) =>
		{
			frm.refresh_fields();
		}
		});


	if (frm.is_new())
	{

		frm.add_custom_button(__("Production Plan"), function() {
            			
			let d = new daffy.ui.Dialog({
    				title: 'Fetch Items From Production Plan',
    				fields: [
        				{
            					label: 'Production Plan ID',
            					fieldname: 'planning',
            					fieldtype: 'Link',
						options: 'Production Plan'
        				}
    				],
    				primary_action_label: 'Fetch',
    				primary_action(values) {

        				daffy.call({
						doc: frm.doc,
						args: {"planning": values.planning},
						method: "items_from_planning",
						callback: (r) =>
						{ frm.refresh_fields(); }
					});
					d.hide();
    				}
			});

			d.show();
        	});
	}
	},


	onload: function(frm){
	   if(frm.doc.production_plan && frm.is_new())
	    {
	        daffy.call({
		    doc: frm.doc,
		    method: "items_from_planning",
		    args: {"planning": frm.doc.production_plan},
		    callback: (r) =>
		      {
			frm.refresh_fields();
		      }
		});
	 }
	}

});
daffy.ui.form.on("Multi Work Order Item", "production_item", function(frm, cdt, cdn) {
	var d = daffy.model.get_doc(cdt, cdn);
	if(d.production_item && frm.is_new())
	{
	  daffy.call({
		doc: frm.doc,
		method: "validate_item",
		args: { item_code: d.production_item, idx: d.idx},
		callback: (r) =>
		{ frm.refresh_fields();	}
		});
       }
});




