daffy.pages['crm-workspace'].on_page_load = function(wrapper) {
	var page = daffy.ui.make_app_page({
		parent: wrapper,
		title: 'CRM Workspace',
		single_column: true
	});

	let $btn = page.set_secondary_action('Refresh', () => refresh(), 'octicon octicon-home');
	//$('.octicon .mega-octicon').css('color', '#026305');
	function refresh(){
		location.reload();
	}

	this.wrapper = $(wrapper);
	this.container = this.wrapper.find('.layout-main-section');
	this.container.append($('<div id="Workspace"></div>'));
	crmWorkspace("#Workspace");
}
