daffy.pages['team-updates'].on_page_load = function(wrapper) {
	var page = daffy.ui.make_app_page({
		parent: wrapper,
		title: __('Team Updates'),
		single_column: true
	});

	daffy.team_updates.make(page);
	daffy.team_updates.run();

	if(daffy.model.can_read('Daily Work Summary Group')) {
		page.add_menu_item(__('Daily Work Summary Group'), function() {
			daffy.set_route('Form', 'Daily Work Summary Group');
		});
	}
}

daffy.team_updates = {
	start: 0,
	make: function(page) {
		var me = daffy.team_updates;
		me.page = page;
		me.body = $('<div></div>').appendTo(me.page.main);
		me.more = $('<div class="for-more"><button class="btn btn-sm btn-default btn-more">'
			+ __("More") + '</button></div>').appendTo(me.page.main)
			.find('.btn-more').on('click', function() {
				me.start += 40;
				me.run();
			});
	},
	run: function() {
		var me = daffy.team_updates;
		daffy.call({
			method: 'accu360.hr.page.team_updates.team_updates.get_data',
			args: {
				start: me.start
			},
			callback: function(r) {
				if(r.message) {
					r.message.forEach(function(d) {
						me.add_row(d);
					});
				} else {
					daffy.show_alert({message:__('No more updates'), indicator:'darkgrey'});
					me.more.parent().addClass('hidden');
				}
			}
		});
	},
	add_row: function(data) {
		var me = daffy.team_updates;

		data.by = daffy.user.full_name(data.sender);
		data.avatar = daffy.avatar(data.sender);
		data.when = comment_when(data.creation);

		var date = daffy.datetime.str_to_obj(data.creation);
		var last = me.last_feed_date;

		if((last && daffy.datetime.obj_to_str(last) != daffy.datetime.obj_to_str(date)) || (!last)) {
			var diff = daffy.datetime.get_day_diff(daffy.datetime.get_today(), daffy.datetime.obj_to_str(date));
			var pdate;
			if(diff < 1) {
				pdate = 'Today';
			} else if(diff < 2) {
				pdate = 'Yesterday';
			} else {
				pdate = daffy.datetime.global_date_format(date);
			}
			data.date_sep = pdate;
			data.date_class = pdate=='Today' ? "date-indicator blue" : "date-indicator";
		} else {
			data.date_sep = null;
			data.date_class = "";
		}
		me.last_feed_date = date;

		$(daffy.render_template('team_update_row', data)).appendTo(me.body)
	}
}