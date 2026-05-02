<template>
  <div class="leads" v-if="!fetching_leads">

	
	<div class="search-wrapper">
	  <h4 style="color: rgb(53, 67, 109);"> - Lead Section - </h4>
    	  <vs-input size="small" label-placeholder="Search" v-model="search"/>
  	</div>

	<vs-list v-if="!fetching_leads">

	<div class="lead-item" :key="col" v-for="col in filteredList" @click="lead(col.name)">
  	 <vs-list-item :title="col.lead_name" :subtitle="col.name">
   	   <template slot="avatar">
      		<vs-avatar :src="createLink(col)" v-if="createLink(col)"/>
		<vs-avatar icon="person" v-else />
    	   </template>
	  
  	  </vs-list-item>

	</div>

     </vs-list>
  </div>

</template>

<script>



export default {
  data(){
	return {
		popupActivo:false,
		fetching_leads: true,
		search: '',
	}
  },

  beforeMount(){
	this.getLeads()
  },

  methods: {
	
	createLink(col){
			var link_ = window.location.origin + col.image;
			if(col.image){
				if(col.image.startsWith("http")){
					return col.image
				}
				else{
					return link_
				}
			}else{return 0}
		},

	getLeads() {
		daffy.call({
			method: 'accu360.crm.doctype.lead.lead.get_leads_for_workspace',
          		callback: r => {
				if(r.message.length > 0){
					this.leads = r.message;
				}
				this.fetching_leads = false;
          		},
          		freeze: true,
			freeze_message: __("Fetching Leads..."),
		});
   	},


  	lead(event) {
		 evntBus.$emit('lead', event);
   	}
  },

  computed: {
    filteredList: function() {
      return this.leads.filter(lead => {
        return lead.lead_name.toLowerCase().includes(this.search.toLowerCase())
      })
    }
  }


}
</script>

<style>

.leads{
	height: 80vh;
	overflow-y: scroll;
	overflow-x: hidden;
}

body {
	font-family: 'Lato', sans-serif;
}

.vs-list--title{
	color: rgb(53, 67, 109);
	font-size: 14px;
}

.vs-list--subtitle{
	color: #4d4d4d;
	font-size: 11px;
}


.search-wrapper {
	height: 80px;
	margin-bottom: 10px;
	
	display: flex;
    	flex-wrap: wrap;
    	align-items: center;
    	justify-content: center;
    	flex-direction: column;
}
.vs-input{
	width: 95%;
}

.vs-input--placeholder.small{
	padding-top: 0.5em;
}
.vs-con-input-label.is-label-placeholder{
	margin-top: 10px;
}

</style>
