<template>

 <div class="event">

  <div class="search-wrapper-event" v-if="!lead">
     <h4 style="color: rgb(53, 67, 109);"> - Event Section - </h4>
  </div>
  
   <div v-if="!lead">
    <div :key="col" v-for="col, index in events">
      <div class="events-full-top">
	<span style="font-size: 14px; color: rgb(53, 67, 109);"><b>{{ col.subject }}</b></span><br/>
	<span style="font-size: 11px; color: #4d4d4d;">Starts On: {{ col.starts_on }}</span><br/>
	<span style="font-size: 11px; color: #4d4d4d;">Status: {{ col.status }}</span>
      </div>

     <div class="events-full-bottom">
	<vs-button color="danger" type="line" size="small" icon="edit" @click="editEventDoc(col.name)"></vs-button>
	<vs-button color="primary" type="line" size="small" icon="east" @click="gotToEvent(col.name)"></vs-button>
     </div>
	<vs-divider></vs-divider>

   </div>
  </div>

  	 <vs-list-item :title="lead_fill_ratio" class="ratings-item" subtitle="Data Filled" v-if="lead">
   	   <template slot="avatar">
	     <vs-icon icon="donut_large" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>

	 <vs-list-item :title="opp_amount" class="ratings-item" subtitle="Opportunity Amount" v-if="lead && opp_amount">
   	   <template slot="avatar">
	     <vs-icon icon="currency_rupee" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>

	  <vs-list-item :title="opp_probability" class="ratings-item" subtitle="Opportunity Probability" v-if="lead && opp_probability">
   	   <template slot="avatar">
	     <vs-icon icon="percent" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>


	  <!--
	  <vs-list-item :title="lead_fill_ratio" class="ratings-item" subtitle="Data Filled" v-if="lead">
   	   <template slot="avatar">
	     <vs-icon icon="query_stats" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>


	  <vs-list-item :title="lead_fill_ratio" class="ratings-item" subtitle="Data Filled" v-if="lead">
   	   <template slot="avatar">
	     <vs-icon icon="equalizer" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>


	  <vs-list-item :title="lead_fill_ratio" class="ratings-item" subtitle="Data Filled" v-if="lead">
   	   <template slot="avatar">
	     <vs-icon icon="scatter_plot" size="large" color="success" class="ratings-icon"></vs-icon>
    	   </template>
  	  </vs-list-item>

	-->
	  

  </div>

</template>

<script>
export default {
 
  data(){
    return {
	events: [],
	lead: "",
	lead_fill_ratio: "",
      	popupActivo:false,
	opp_probability: 0,
	opp_amount: 0,
    }
  },

   beforeMount(){
	this.getEvents()
  },

  created: function () {
    
      evntBus.$on('lead', lead => {
	this.lead = lead;
	this.getLeadFillRatio();
	this.getOpportunityAmountProb();

      });
      
  },

  methods: {

	gotToEvent(event){
		daffy.set_route('Form', 'Event', event);

	},

	editEventDoc(event){
	   var lead = this.lead;
	   daffy.call({
		args: {"event": event},
		method: 'accu360.crm.doctype.lead.lead.edit_event_doc',
          	callback: r => {
			if(r.message){
				let d = new daffy.ui.Dialog({
    				title: 'Edit Event',
				fields: r.message.table_fields,
    			   	primary_action_label: 'Save',
    			   	primary_action(values) {
        				d.hide();

					daffy.call({
						method: 'accu360.crm.doctype.lead.lead.edit_save_event_doc',
						args: {"event": event, "values": values},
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

	getEvents() {
		daffy.call({
			method: 'accu360.crm.doctype.lead.lead.get_events_for_workspace',
          		callback: r => {
				if(r.message.length > 0){
					this.events = r.message;
				}
				this.fetching_leads = false;
          		},
          		freeze: true,
			freeze_message: __("Fetching events..."),
		});
   	},

	getLeadFillRatio() {
		daffy.call({
			method: 'accu360.crm.doctype.lead.lead.get_lead_field_fill_ratio',
			args: {"lead": this.lead},
          		callback: r => {
				this.lead_fill_ratio = r.message+"%";
          		},
          		freeze: true,
			freeze_message: __("Fetching Lead Fill Ratio..."),
		});
   	},
	
	getOpportunityAmountProb() {
		daffy.call({
			method: 'accu360.crm.doctype.lead.lead.get_opportunity_amount_prob',
			args: {"lead": this.lead},
          		callback: r => {
				//this.lead_fill_ratio = r.message+"%";
				this.opp_probability = r.message.probability;
				this.opp_amount = r.message.amount;
          		},
          		freeze: true,
			freeze_message: __("Fetching Lead Fill Ratio..."),
		});
   	},
  }

}
</script>

<style>


body {
  font-family: 'Lato', sans-serif;
}

.events-full-top{
	width: 100%;
	float: left;
	text-align: justify;
	padding-bottom: 5px;
	padding-left: 5px;

}
.events-full-bottom{
	width: 100%;
	display: flex;
	justify-content: flex-end;
}

.events-item{
	text-align: justify;
	float: left;
}

.ratings-item .vs-list--title{
	font-size: 18px;
	color: rgb(53, 67, 109);
}
.ratings-item .vs-list--subtitle{
	font-size: 14px;
	color: #4d4d4d;
}

.ratings-icon{
	margin-right: 20px;
}


.task-container-ratings{
	width: 100%;
	padding: 1%;
	vertical-align: middle;
}
.search-wrapper-event {
	height: 40px;
	margin-bottom: 10px;
	display: flex;
    	flex-wrap: wrap;
    	align-items: center;
    	justify-content: center;
    	flex-direction: column;
}


.event{
	height: 80vh;
	overflow-y: scroll;
	overflow-x: hidden;
}

::-webkit-scrollbar {
    	width: 0;
    	background: transparent;
}
</style>
