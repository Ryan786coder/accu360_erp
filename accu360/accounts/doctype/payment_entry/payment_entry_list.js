daffy.listview_settings['Payment Entry'] = {

	onload: function(listview) {
		if (listview.page.fields_dict.party_type) {
			listview.page.fields_dict.party_type.get_query = function() {
				return {
					"filters": {
						"name": ["in", Object.keys(daffy.boot.party_account_types)],
					}
				};
			};
		}
	}
};