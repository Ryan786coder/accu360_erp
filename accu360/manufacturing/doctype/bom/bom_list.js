daffy.listview_settings['BOM'] = {
	add_fields: ["is_active", "is_default", "total_cost"],
	get_indicator: function(doc) {
		if(doc.is_default) {
			return [__("Default"), "green", "is_default,=,Yes"];
		} else if(doc.is_active) {
			return [__("Active"), "blue", "is_active,=,Yes"];
		} else if(!doc.is_active) {
			return [__("Not active"), "darkgrey", "is_active,=,No"];
		}
	},

	refresh: function(listview) {
		listview.page.add_menu_item(__("Update Cost"), function() {


			daffy.confirm('Will update cost for all BOMs and Sub-BOMs! Are You sure?',
    				() => {
				daffy.show_alert({
    						message:__('Updating Cost.... this may take some time'),
    						indicator:'green'
					}, 5);
        			daffy.call({
					method:'accu360.manufacturing.doctype.bom.bom.update_cost_all',
					callback: function() {
						listview.refresh();
						daffy.show_alert({
    							message:__('Cost Updated 🎉'),
    							indicator:'green'
						}, 5);
					}
			   });
    			   }, () => {
        				daffy.show_alert({
    						message:__('Cost Update Operation Cancelled !'),
    						indicator:'red'
					}, 5);
    			   });
		});
	}
};

