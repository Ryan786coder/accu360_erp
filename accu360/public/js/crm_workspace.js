import Workspace from "./crm-workspace/crm-workspace.vue";

import VueSessionStorage from "vue-sessionstorage";
Vue.use(VueSessionStorage);

window.evntBus = new Vue();
window.crmWorkspace = function (mount_to) {
	return new Vue({
		components: { Workspace },
		el: mount_to,
		template: "<Workspace />"
	});
};
