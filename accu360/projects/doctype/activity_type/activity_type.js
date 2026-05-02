daffy.ui.form.on("Activity Type", {
	refresh: function(frm) {
		frm.add_custom_button(__("Activity Cost per Employee"), function() {
			daffy.route_options = {"activity_type": frm.doc.name};
			daffy.set_route("List", "Activity Cost");
		});
	}
});
