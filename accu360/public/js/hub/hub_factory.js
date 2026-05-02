daffy.provide('accu360.hub');

daffy.views.MarketplaceFactory = class MarketplaceFactory extends daffy.views.Factory {
	show() {
		is_marketplace_disabled()
			.then(disabled => {
				if (disabled) {
					daffy.show_not_found('Marketplace');
					return;
				}

				if (daffy.pages.marketplace) {
					daffy.container.change_to('marketplace');
					accu360.hub.marketplace.refresh();
				} else {
					this.make('marketplace');
				}
			});
	}

	make(page_name) {
		const assets = [
			'/assets/js/marketplace.min.js'
		];

		daffy.require(assets, () => {
			accu360.hub.marketplace = new accu360.hub.Marketplace({
				parent: this.make_page(true, page_name)
			});
		});
	}
};

function is_marketplace_disabled() {
	return daffy.call({
		method: "accu360.hub_node.doctype.marketplace_settings.marketplace_settings.is_marketplace_enabled"
	}).then(r => r.message)
}
