<template>

 <div class="centerx">
  <vs-row vs-w="12">
   <vs-col vs-type="flex" vs-justify="center" vs-align="flex-start" vs-lg="2" vs-sm="4" vs-xs="12" >
    <Leads />
   </vs-col>
   <vs-col vs-type="flex" vs-justify="center" vs-align="flex-start" vs-lg="8" vs-sm="4" vs-xs="12">
    <div class="wide-lead">
      <Center />
     </div>
   </vs-col>
   <vs-col vs-type="flex" vs-justify="center" vs-align="flex-start" vs-lg="2" vs-sm="4" vs-xs="12">
    <Events />
   </vs-col>

</vs-row>


    <vs-popup style="color: red;"
      background-color="#028db8" title="Small Screen Size Detected" :active.sync="popupActivo">
      <p>
      		<b style="color: red;">Width: {{ window.width }}</b><br/>
		<b style="color: red;">Minimum screen size required: 1280*800</b>
		<br><br><br><br>
		<b style="color: red;">Note:<br>If outside Workspace, kindly refresh/reload the page.</b>

      </p>
    </vs-popup>

    <div class="global-buttons">
     <vs-button color="primary" type="line" icon="add" @click="createLead()">Lead</vs-button>
     <vs-button color="primary" type="line" icon="speaker_notes" @click="createEvent()">Event</vs-button>
     <vs-button color="success" type="line" icon="call">Call</vs-button>
    </div>

  </div>
</template>

<script>
import Leads from "./leads.vue";
import Events from "./events.vue";
import LeadRatings from "./lead_ratings.vue";
import Center from "./center_lead.vue";

export default {

  props: ["lead"],
  components: { Leads, Events, Center },

  data(){
    return {
      popupActivo:false,
      window: {
            width: 0,
            height: 0
        }
    }
  },

  created: function () {
    this.$nextTick(function () {
      evntBus.$on('lead', lead => {
	this.lead = lead;
	this.$forceUpdate();

      });
     });

    window.addEventListener('resize', this.handleResize);
    this.handleResize();

  },

  destroyed() {
	window.removeEventListener('resize', this.handleResize);
  },


  methods: {

	createLead(){
	   var lead = this.lead;
	   daffy.call({
		method: 'accu360.crm.doctype.lead.lead.crm_create_lead',
          	callback: r => {
			if(r.message){
				let d = new daffy.ui.Dialog({
    				title: 'Create Lead',
				fields: r.message.table_fields,
    			   	primary_action_label: 'Save',
    			   	primary_action(values) {
        				d.hide();
					daffy.call({
						method: 'accu360.crm.doctype.lead.lead.crm_save_lead',
						args: {"values": values},
          					callback: r => {
								daffy.show_alert({
									message:__('Saved Successfully'),
									indicator:'green'
								}, 5);
						},
          					freeze: true,
						freeze_message: __("Processing..."),
					});
    				}
				});

				d.show();
				d.$wrapper.find('.modal-dialog').css("width", "70%");
			}

          	},
          	freeze: true,
		freeze_message: __("Processing..."),
	    });
	},
	
	createEvent(){
	   var lead = this.lead;
	   daffy.call({
		method: 'accu360.crm.doctype.lead.lead.crm_create_event',
          	callback: r => {
			if(r.message){
				let d = new daffy.ui.Dialog({
    				title: 'Create Event',
				fields: r.message.table_fields,
    			   	primary_action_label: 'Save',
    			   	primary_action(values) {
        				d.hide();
					daffy.call({
						method: 'accu360.crm.doctype.lead.lead.crm_save_event',
						args: {"values": values},
          					callback: r => {
								daffy.show_alert({
									message:__('Saved Successfully'),
									indicator:'green'
								}, 5);
						},
          					freeze: true,
						freeze_message: __("Processing..."),
					});
    				}
				});

				d.show();
				d.$wrapper.find('.modal-dialog').css("width", "70%");
			}

          	},
          	freeze: true,
		freeze_message: __("Processing..."),
	    });
	},

	handleResize() {
            this.window.width = window.innerWidth;
            this.window.height = window.innerHeight;
	    /*
	    if(this.window.width < 1050){
		this.popupActivo = true;
	    }
	    else {this.popupActivo = false;}

	    */
        }
  }

}

</script>


<style>

.centerx{
	height: 85vh;
}

.global-buttons{
	width: 100%;
	height: 5%;
	border-top: 1px solid #d1d8dd;
}
.wide-lead{
	border-left: 1px solid #d1d8dd;
	border-right: 1px solid #d1d8dd;
	width: 100%;
	height: 100%;
}

</style>

