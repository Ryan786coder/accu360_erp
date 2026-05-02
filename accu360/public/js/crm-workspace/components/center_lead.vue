<template>

  <div class="center-lead">
	
		<vs-row v-if="!lead">
  		<vs-col vs-type="flex" vs-justify="flex-end" vs-align="center" vs-w="12">
		  <h6 style="color: gray; padding-right: 5%;">{{ filters_message}}</h6>
    		  <vs-button color="rgb(178, 70, 224)" class="vs-btn-filter" size="small" type="line" icon="filter_alt" @click="filterCharts()">Filter</vs-button>
		  <vs-button color="rgb(178, 70, 224)" class="vs-btn-filter" size="small" type="line" icon="filter_alt_off" @click="clearFilter()">Clear</vs-button>
  		</vs-col>
		</vs-row>
		

		<vs-row
		vs-align="center"
		vs-type="flex" vs-justify="space-around" vs-w="12" v-if="!lead">

			<div class="main">
					<div class="row sparkboxes mt-4 mb-4">
              					<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									
									<div id="card1">
									  <vs-list-item class="vs-list-item-card" :title="total_leads" subtitle="Total Lead">
									  <template slot="avatar">
	     								  <vs-icon icon="groups" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">

									<div id="card2">
									  <vs-list-item class="vs-list-item-card" :title="opportunity_value" subtitle="Opportunity Value">
									  <template slot="avatar">
	     								  <vs-icon icon="flare" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									<div id="card3">
									  <vs-list-item class="vs-list-item-card" :title="quotation_value" subtitle="Quotation Value">
									  <template slot="avatar">
	     								  <vs-icon icon="receipt" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									<div id="card4">
									  <vs-list-item class="vs-list-item-card" :title="sales_order_value" subtitle="Order Value">
									  <template slot="avatar">
	     								  <vs-icon icon="shopping_cart" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						
					</div>

					<div class="row sparkboxes2 mt-4 mb-4">
              					<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									
									<div id="card1">
									  <vs-list-item class="vs-list-item-card" :title="active_leads" subtitle="Active Leads">
									  <template slot="avatar">
	     								  <vs-icon icon="groups" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">

									<div id="card2">
									  <vs-list-item class="vs-list-item-card" :title="active_opportunity" subtitle="Active Opportunities">
									  <template slot="avatar">
	     								  <vs-icon icon="flare" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									<div id="card3">
									  <vs-list-item class="vs-list-item-card" :title="active_quotation" subtitle="Active Quotations">
									  <template slot="avatar">
	     								  <vs-icon icon="receipt" size="large" color="success"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						<div class="col-md-3">
                					<div class="box">
                  						<div class="wrapper">
									<div id="card4">
									  <vs-list-item class="vs-list-item-card" :title="lost_quotation" subtitle="Lost Quotations">
									  <template slot="avatar">
	     								  <vs-icon icon="gpp_bad" size="large" color="danger"></vs-icon>
    	   								  </template>
  	  								  </vs-list-item>
									</div>
								</div>
                					</div>
              					</div>
						
					</div>

            				<div class="row sparkboxes mt-4 mb-4">
              					<div class="col-md-4">
                					<div class="box">
                  						<div class="wrapper">
									<div class="box-title">Lead to Opportunity</div>
									<div id="spark1"></div>
								</div>
                					</div>
              					</div>
              					<div class="col-md-4">
                					<div class="box">
                  						<div class="wrapper">
									<div class="box-title">Lead to Quotation</div>
									<div id="spark2"></div>
								</div>
                					</div>
              					</div>
              					<div class="col-md-4">
                					<div class="box">
                  						<div class="wrapper">
									<div class="box-title">Status</div>
									<div id="spark3"></div>
								</div>
                					</div>
              					</div>
					</div>

	   				<div class="row mt-5 mb-4">
              					<div class="col-md-8">
                					<div class="box">
							     
							    	<div class="wrapper">
							       	<div class="box-title" style="padding-bottom: 10px;">Top 5 Orders</div>
								<!-- ----------------------------------- Table --------------------------- -->
								<vs-table :data="sales_tab" class="vue-table">
      								  <template slot="thead">
        							   <vs-th>ID</vs-th>
								   <vs-th>Customer</vs-th>
								   <vs-th>Amount</vs-th>
								  </template>

      								<template>
        							   <vs-tr :key="col" v-for="col in sales_tab" >
          							    <vs-td>
            							     {{col.name}}
          							    </vs-td>
								    <vs-td>
            							     {{col.customer}}
          							    </vs-td>
								    <vs-td>
            							     {{col.grand_total}}
          							    </vs-td>
					
								  </vs-tr>
      								</template>
    							       </vs-table>
							   <!-- ----------------------------------- Table --------------------------- -->
							   	</div>

								<br>

							     <div class="wrapper">
								<div class="box-title" style="padding-bottom: 10px;">Top 5 Quotations</div>
								<!-- ----------------------------------- Table --------------------------- -->
								<vs-table :data="quotation_tab" class="vue-table">
      								  <template slot="thead">
        							   <vs-th>ID</vs-th>
								    <vs-th>Customer</vs-th>
								     <vs-th>Amount</vs-th>
								  </template>

      								<template>
        							   <vs-tr :key="col" v-for="col in quotation_tab" >
          							    <vs-td>
            							     {{col.name}}
          							    </vs-td>
								    <vs-td>
            							     {{col.customer_name}}
          							    </vs-td>
								    <vs-td>
            							     {{col.grand_total}}
          							    </vs-td>
					
								  </vs-tr>
      								</template>
    							       </vs-table>
							   <!-- ----------------------------------- Table --------------------------- -->
							    </div>

								<br>


								<div class="wrapper">
							       <div class="box-title" style="padding-bottom: 10px;">Top 5 Opportunities</div>
								<!-- ----------------------------------- Table --------------------------- -->
								<vs-table :data="opportunity_tab" class="vue-table">
      								  <template slot="thead">
        							   <vs-th>ID</vs-th>
								    <vs-th>Customer</vs-th>
								     <vs-th>Amount</vs-th>
								      <vs-th>Probability</vs-th>
								  </template>

      								<template>
        							   <vs-tr :key="col" v-for="col in opportunity_tab" >
          							    <vs-td>
            							     {{col.name}}
          							    </vs-td>
								    <vs-td>
            							     {{col.customer_name}}
          							    </vs-td>
								    <vs-td>
            							     {{col.opportunity_amount}}
          							    </vs-td>
								    <vs-td>
            							     {{col.probability}}
          							    </vs-td>
					
								  </vs-tr>
      								</template>
    							       </vs-table>
							   <!-- ----------------------------------- Table --------------------------- -->
							   </div>

                					</div>
              					</div>
	      					<div class="col-md-4">
                					<div class="box">
                  						<div class="wrapper">
							       	  <div class="box-title" style="padding-bottom: 5px;">Lead Generated</div>
								  <div id="fullwidth-right"></div>
							   	</div>

								<br>

								<div class="wrapper">
							       	  <div class="box-title" style="padding-bottom: 10px;">Top 5 Opportunities</div>
								  <div id="fullwidth-right4"></div>
							   	</div>
								

                					</div>
              					</div>
            				</div>

			</div>

		</vs-row>


			<!-- --------------------------- Dashboard Lead Section ----------------------------- -->

		       <div class="container-wrapper" style="height: 35vh; overflow-y: scroll;">
			 <div class="container" v-if="!fetching_fields">

			  <div class="text-box" :key="col" v-for="col in fields" v-if="fields && col.value">
			    <label class="form-control-lead-label" v-if="col.fieldtype != 'HTML'">{{ col.label }}</label>
			    <div class="form-control-notes" v-if="col.fieldtype == 'Text Editor'" v-html="col.value"></div>
			     <div class="form-control-crm" v-if="col.fieldtype != 'Text Editor' && col.fieldtype != 'HTML'">{{ col.value }}</div>
			    </div>
			 </div>

			<vs-divider class="form-control-lead-label" v-if="contact_list && !fetching_fields"><b>Contacts</b></vs-divider>
			 <div class="container">
			  <div class="text-box" :key="cons" v-for="cons in contact_list" v-if="contact_list">
			    <div class="form-control-crm" v-html="cons"></div>
			   </div>
			  </div>

			<vs-divider class="form-control-lead-label" v-if="address_list && !fetching_fields"><b>Addresses</b></vs-divider>
			 <div class="container">
			  <div class="text-box" :key="adds" v-for="adds in address_list" v-if="address_list">
			   <div class="form-control-crm" v-html="adds"></div>
			   </div>
			 </div>

		    </div>
		<vs-divider v-if="lead"></vs-divider>

 	<div class="center-lead-wrapper" v-if="!fetching_fields">
	  <vs-tabs alignment="center">
      	   <vs-tab label="Timeline">
             	<div class="task-container" :key="col" v-for="col in comments">
			<div class="tabs-card-left">
				<b class="form-control-lead-label" v-html="col.content"></b><br/>
				Owner: {{ col.owner }}<br/>
				Creation: {{ col.creation }}<br/>

			</div>
			<vs-divider></vs-divider>
		</div>
           </vs-tab>
           <vs-tab label="Call">
             <div><b>Under Development</b></div>
           </vs-tab>
           <vs-tab label="Email">
            	<div class="task-container" :key="col" v-for="col in comments_communi">
			<div class="tabs-card-left">
				<b class="form-control-lead-label" v-html="col.content"></b><br/>
				Sent/Received: {{ col.sent_or_received }}<br/>
				Owner: {{ col.owner }}<br/>
				Creation: {{ col.creation }}<br/>

			</div>
			<vs-divider></vs-divider>
		</div>
           </vs-tab>
           <vs-tab label="ToDO">
            <div class="task-container" :key="col" v-for="col in todos">
			<div class="tabs-card-left">
				<b class="form-control-lead-label" v-html="col.description"></b>
				Due Date: {{ col.date }}<br/>
				Allocated to: {{ col.owner }}<br/>
				Status: <b><span :style="{'color': col.color}">{{ col.status }}</span></b><br/>
				Priority: <b>{{ col.priority }}</b>
			</div>
			<vs-divider></vs-divider>
		</div>
           </vs-tab>


	   <vs-tab label="Event">
           	<div class="task-container" :key="col" v-for="col in events">
			<div class="tabs-card-left">
				<b class="form-control-lead-label" v-html="col.subject"></b><br/>
				Starts On: {{ col.starts_on }}<br/>
				Ends On: {{ col.starts_on }}<br/>
				Status: <b><span :style="{'color': col.color}">{{ col.status }}</span></b><br/>
			</div>
			<vs-divider></vs-divider>
		</div>

           </vs-tab>
         </vs-tabs>
	</div>	

	 <div class="global-buttons-center" v-if="!fetching_fields">
		<vs-button color="rgb(178, 70, 224)" class="vs-btn-lead" size="small" type="line" icon="edit_note" @click="LeadQuickEdit()">Quick Edit</vs-button>
		<vs-button color="rgb(178, 70, 224)" class="vs-btn-lead" size="small" type="line" icon="speaker_notes" @click="LeadCreateEvent()">Event</vs-button>
		<vs-button color="success" class="vs-btn-lead" size="small" type="line" icon="call">Call</vs-button>
		<vs-button color="rgb(178, 70, 224)" class="vs-btn-lead" size="small" type="line" icon="email" @click="sendEmail()">Email</vs-button>
		<vs-button color="danger" class="vs-btn-lead" size="small" type="line" icon="change_circle" @click="convertLead()">Convert</vs-button>
		<vs-button color="rgb(178, 70, 224)" class="vs-btn-lead" size="small" type="line" icon="east" @click="editLead()">Edit</vs-button>
	      </div>

  </div>

</template>

<script>
export default {
 
  data(){
    return {
	lead: "",
	doc: {},
	fields: [],
	events: [],
	todos: [],
	comments: [],
	comments_communi: [],
	contact_list: [],
	address_list: [],
	fill_ratio: "",
	fetching_fields: true,
	popupActivo:false,
	fetching_chart: true,
	total_leads: "",
	active_leads: "",
	active_opportunity: "",
	active_quotation: "",
	lost_quotation: "",
	opportunity_value: "",
	quotation_value: "",
	sales_order_value: "",
	lead_to_opportunity: "",
	lead_to_quotation: "",
	status_labels: [],
	status_values: [],
	opportunity_tab: [],
	quotation_tab: [],
	sales_tab: [],
	target_achieved_perc: "",
	filters_message: "Showing data from last 30 days",
	lead_line_labels: [],
	lead_line_values: [],
    }
  },

  beforeMount(){
	if(!this.lead){
		this.get_chart_data()
	}
  },

  methods: {

	get_chart_data(from_date, to_date) {
		var ref = this;
		var from_date = ref.$session.get("from_date");
		var to_date = ref.$session.get("to_date");

		if(!from_date && !to_date){
			this.filters_message = "Showing data from last 30 days"
		}
		else if (from_date && to_date){
			this.filters_message = "Showing data from " + from_date + " to " + to_date;
		}


	   daffy.call({
		method: 'accu360.crm.doctype.lead.lead.get_chart_data',
		args: {"from_date": from_date, "to_date": to_date},
          	callback: r => {
			if(r.message){
				this.total_leads = r.message.total_leads;
				this.active_leads = r.message.active_leads;
				this.active_opportunity = r.message.active_opportunity;
				this.active_quotation = r.message.active_quotation;
				this.lost_quotation = r.message.lost_quotation;
				this.opportunity_value = r.message.opportunity_value;
				this.quotation_value = r.message.quotation_value;
				this.sales_order_value = r.message.sales_order_value;
				this.lead_to_opportunity = r.message.lead_to_opportunity;
				this.lead_to_quotation = r.message.lead_to_quotation;
				this.status_labels = r.message.status_labels;
				this.status_values = r.message.status_values;
				this.opportunity_tab = r.message.opportunity_tab;
				this.quotation_tab = r.message.quotation_tab;
				this.sales_tab = r.message.sales_tab;
				this.target_achieved_perc = r.message.target_achieved_perc;
				this.lead_line_labels = r.message.lead_line_labels;
				this.lead_line_values = r.message.lead_line_values;

				daffy.provide('daffy.apexcharts');

				// --------------------- Lead to Opportunity ------------------------------
				var options7 = {
          			   series: [this.lead_to_opportunity],
          			   chart: {
					id: 'circle-1',
          				height: 200,
          				type: 'radialBar',
        			   },
        			   plotOptions: {
          				radialBar: {
            					hollow: {
              						size: '70%',
            					}
          				},
        			   },
				   colors: ["#03a303"],
				   fill: {
    					type: "gradient",
    					gradient: {
      						shade: "dark",
      						type: "vertical",
      						gradientToColors: ["#1c4f1c"],
      						stops: [0, 100]
    					}
  				   },
        			   labels: ['Opportunity'],
        			   };
        			   var chart7 = new ApexCharts(document.querySelector("#spark1"), options7);
        			 chart7.render();

				// --------------------- Lead to Quotation ------------------------------
				var options2 = {
          			   series: [this.lead_to_quotation],
          			   chart: {
					id: 'circle-2',
          				height: 200,
          				type: 'radialBar',
        			   },
        			   plotOptions: {
          				radialBar: {
            					hollow: {
              						size: '70%',
            					}
          				},
        			   },
				   colors: ["#7438f5"],
				   fill: {
    					type: "gradient",
    					gradient: {
      						shade: "dark",
      						type: "vertical",
      						gradientToColors: ["#443369"],
      						stops: [0, 100]
    					}
  				   },
        			   labels: ['Quotation'],
        			   };
        			   var chart2 = new ApexCharts(document.querySelector("#spark2"), options2);
        			 chart2.render();

				// --------------------------- Pie ----------------------------------------
				var options_pie = {
          			   series: this.status_values,
          			   chart: {
					id: 'pie',
          				type: 'donut',
        			   },
        			   labels: this.status_labels,
				   colors: ["#800000", "#008080", "#006400", "#DC143C", "#FF8C00", "#1E90FF", "#00008B", "#4B0082", "#8B4513", "#ff0000"],
				   plotOptions: {
    					pie: {
      						 donut: {
      							size: '80%',
     		 					labels: {
        							show: true,
        							name: {
          								show: true,
          								fontSize: '14px',
          								fontFamily: 'Helvetica, Arial, sans-serif',
          								fontWeight: 600,
          								color: undefined,
          								offsetY: -10,
          								formatter: function (val) {
            									return val
          								}
        							},
        							value: {
          								show: true,
          								fontSize: '14px',
          								fontFamily: 'Helvetica, Arial, sans-serif',
          								fontWeight: 400,
          								color: undefined,
          								offsetY: 16,
          								formatter: function (val) {
            									return val+"%"
          								}
        							}
							}
						}
					}
				   },
				   tooltip: {
      					enabled: false
				   },	
        			   responsive: [{
          				breakpoint: 480,
          				options: {
            					chart: {
              						width: 150,
							height: 200
            					},
            					legend: {
              						position: 'bottom'
            					}
          				  }
        			      }],

				    responsive: [{
          				breakpoint: 5000,
          				options: {
						dataLabels: {
          						enabled: false,
       						},
						
            					legend: {
              						position: 'right'
            					}
          				  }
        			      }]

				    
        		            };

        			   var chart3 = new ApexCharts(document.querySelector("#spark3"), options_pie);
        		           chart3.render();


				  // ---------------------- Progress ---------------------------
				  var optionsProgress = {
  					chart: {
    						height: 50,
    						type: "bar",
    						stacked: true,
    						sparkline: {
      							enabled: true
    						}
  					},
  					plotOptions: {
    						bar: {
      							horizontal: true,
      							barHeight: "20%",
     	 						colors: {
        							backgroundBarColors: ["#edf6ff"]
      							}	
    						}
  					},
  					colors: ["#03ba00"],
  					stroke: {
    						width: 0
  					},
  					series: [{
      						data: [this.target_achieved_perc]
    					}],
  					fill: {
    						type: "gradient",
    							gradient: {
      								gradientToColors: ["#025201"]
    						}
  					},
  					subtitle: {
    						floating: true,
    						align: "right",
    						offsetY: 0,
    						text: this.target_achieved_perc+"%",
    						style: {
      							fontSize: "14px"
    						}
  					},
  					tooltip: {
    						enabled: false
  					},
  					xaxis: {
    						categories: ["Sales Target Achieved"]
  					},
  					yaxis: {
    						max: 100
  					}
				};

				var optionsProgress1 = new ApexCharts(document.querySelector("#fullwidth-right"), optionsProgress);
        		        optionsProgress1.render();
				
				// ------------------------------------- Line Chart ----------------------------------------
				  var options6 = {
  					chart: {
						id: 'sinv_analytics',
						sparkline: {
            						enabled: false
          					},
						toolbar: {
      							show: false
    						},
						height: 300,
    						type: 'area',
						stacked: true,
						stroke: {
  							curve: 'smooth',
							width: '55%',
						},
						zoom: {
							enabled: false
						},
						fill: {
        						opacity: 0.35,
							gradient: {
      								enabled: true,
      								opacityFrom: 0.55,
      								opacityTo: 0
    								}
  						},
						dropShadow: {
        						enabled: false,
							blur: 3,
        						opacity: 0.35
    						}
  					},

					dataLabels: {
          					enabled: false
        				},
					plotOptions: {
    						bar: {
      							columnWidth: '55%',
    						}
  					},
					colors: ["#4d97f7", "#02e391", "#cc37fa", "#095700", "#fa4737"],
  					series: [{
    							name: 'Leads',
    							data: this.lead_line_values
  						}],
					xaxis: {
    						categories: this.lead_line_labels
  					}
					
				   };

        		           var chart6 = new ApexCharts(document.querySelector("#fullwidth-right4"), options6);
        		           chart6.render();



			  }
			  this.fetching_chart = false;
			
          	   },
          	   freeze: true,
		   freeze_message: __("Generating Charts..."),
	  });
   	},




	filterCharts(){
		var ref = this;
		let d = new daffy.ui.Dialog({
    		title: 'Filter Charts',
    		fields: [
        	{
            		label: 'From Date',
            		fieldname: 'from_date',
            		fieldtype: 'Date',
			reqd: 1
        	},
        	{
            		label: 'To Date',
            		fieldname: 'to_date',
            		fieldtype: 'Date',
			reqd: 1
        	}
    	],
    	primary_action_label: 'Filter',
    	primary_action(values) {
		
		// --------------- Filter to Session Storage ----------------
		 ref.$session.set("from_date", values.from_date);
		 ref.$session.set("to_date", values.to_date);

		 location.reload();

        	d.hide();
    	}
	});

	d.show();




	},


	clearFilter(){
		this.$session.clear("from_date");
		this.$session.clear("to_date");
		daffy.show_alert({
			message:__('Filters Cleared...'),
			indicator:'green'
		}, 5);
	},

	LeadQuickEdit(){
	   var lead = this.lead;
	   daffy.call({
		method: 'accu360.crm.doctype.lead.lead.get_lead_quick_edit_fields',
		args: {"lead": this.lead},
          	callback: r => {
			if(r.message){
				let d = new daffy.ui.Dialog({
    				title: 'Lead Quick Edit',
    				fields: [
        				{
            					label: 'Status',
            					fieldname: 'status',
            					fieldtype: 'Select',
						options: r.message.options,
						default: this.doc.status
        				},
					{
            					label: 'Follow Up/ Next Contact Date',
            					fieldname: 'contact_date',
            					fieldtype: 'Datetime',
						default: this.doc.contact_date
        				},
					{
            					label: 'Ends On',
            					fieldname: 'ends_on',
            					fieldtype: 'Datetime',
        				}
    				],
    			   	primary_action_label: 'Save',
    			   	primary_action(values) {
        				d.hide();
					daffy.call({
						method: 'accu360.crm.doctype.lead.lead.set_lead_quick_edit_fields',
						args: {"lead": lead, "values": values},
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
			}

          	},
          	freeze: true,
		freeze_message: __("Processing..."),
	    });
	},

	LeadCreateEvent(){
	   var lead = this.lead;
	   daffy.call({
		method: 'accu360.crm.doctype.lead.lead.get_lead_create_event',
		args: {"lead": this.lead},
          	callback: r => {
			if(r.message){
				let d = new daffy.ui.Dialog({
    				title: 'Lead - Create Event',
				fields: r.message.table_fields,
    			   	primary_action_label: 'Save',
    			   	primary_action(values) {
        				d.hide();
					daffy.call({
						method: 'accu360.crm.doctype.lead.lead.set_lead_create_event',
						args: {"lead": lead, "values": values},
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


	getLeadFields() {
		daffy.call({
			method: 'accu360.crm.doctype.lead.lead.get_lead_fields',
			args: {"lead": this.lead},
          		callback: r => {
				if(r.message){
					this.fields = r.message.fields;
					this.events = r.message.events;
					this.todos = r.message.todos;
					this.comments = r.message.comments;
					this.comments_communi = r.message.comments_communi;
					this.address_list = r.message.address_list;
					this.contact_list = r.message.contact_list;
					this.doc = r.message.doc;
				}
				this.fetching_fields = false;
          		},
          		freeze: true,
			freeze_message: __("Fetching Fields..."),
		});
   	},

	editLead() {
		daffy.set_route('Form', 'Lead', this.lead);
   	},

	sendEmail() {
		var args = {doc: this.doc};
		new daffy.views.CommunicationComposer(args);
		
   	},
	
	convertLead() {
		var lead = this.lead;

		let d = new daffy.ui.Dialog({
    		title: 'Convert Lead',
    		fields: [
		{
			label: 'Convert To',
            		fieldname: 'document',
            		fieldtype: 'Select',
			options: ["Customer", "Opportunity", "Quotation"],
			reqd: 1
        	},
    		],
    		primary_action_label: 'Proceed',
    		primary_action(values) {
        		d.hide();

			if(values.document == "Customer")
			{
				daffy.model.open_mapped_doc({
					method: "accu360.crm.doctype.lead.lead.make_customer",
					source_name: lead
				});
			}
			else if(values.document == "Opportunity")
			{
				daffy.model.open_mapped_doc({
					method: "accu360.crm.doctype.lead.lead.make_opportunity",
					source_name: lead
				});
			}
			else if(values.document == "Quotation")
			{
				daffy.model.open_mapped_doc({
					method: "accu360.crm.doctype.lead.lead.make_quotation",
					source_name: lead
				});
			}
    		}
		});
		d.show();
		
   	}
  },

  created: function () {
    
      evntBus.$on('lead', lead => {
	this.lead = lead;
	this.getLeadFields();
	

      });
      
  },

}
</script>
<style>

body {
  font-family: 'Lato', sans-serif;
}

.vs-btn-lead .vs-button--text{
	font-weight: 900;
}
.text-box{
	float: left;
	width: 30%;
	padding: 0.7%;
}
.global-buttons-center{
	width: 50%;
	height: 5%;
	border-top: 1px solid #d1d8dd;
	float: right;
	z-index: 1;
}
.center-lead{
	height: 80vh;
	overflow-y: scroll;
	font-size: 14px;
}
.center-lead-wrapper{
	height: 35vh;
	overflow-y: scroll;
}
.form-control-lead-label{
	color: rgb(53, 67, 109);
}

.form-control-crm{
	padding: 3px;
	width: 220px;
	height: auto;
	color: #4d4d4d;
	background-color: #d1dcf0;
	border-radius: 8px;
	border: none;
	overflow-wrap: break-word;
	font-family: 'Lato', sans-serif;
}
.form-control-notes{
	width: 220px;
	height: 170px;
	padding: 3px;
	overflow-x: scroll;
	color: #4d4d4d;
	background-color: #d1dcf0;
	border-radius: 8px;
	border: none;
	overflow-wrap: break-word;
	font-family: 'Lato', sans-serif;
}


.tabs-card-left{
	width: 90%;
	float: left;
	padding-bottom: 5px;
	color: #4d4d4d;
}

.task-container{
	vertical-align: middle;
	padding: 5px;
}

@media only screen and (max-width: 1250px) {
	.text-box{
		width: 45%;
		float: left;
		padding: 1%;
	}
}

@media only screen and (max-width: 900px) {
	.text-box{
		width: 80%;
		float: left;
		padding: 1.5%;
	}
}









.vs-list-item-card .vs-list--title{
	font-size: 16px;
	color: rgb(53, 67, 109);
}

.vs-list-item-card .vs-list--subtitle{
	font-weight: 600;
}


.vs-list-item-card .vs-list--avatar{
	padding-top: 5%;
	padding-right: 3%;	
}

.vs-list-item-card{
	border: none;
}

.vs-btn-filter{
	margin-right: 1%;
}

#spark1, #spark2, #spark3{
	min-height: 200px;
}

#card1, #card2, #card3, #card4, #card5{
	min-height: 80px;
}

.wrapper{
	min-height: 80px;
	background-color: #fff;
	box-shadow: 0px 1px 22px -8px #607D8B;
	overflow: hidden;
	font-size: 12px;
	font-weight: 400;	
}


.main{
	width: 100%;
	padding-top: 1%;
	padding-bottom: 1%;
	padding-left: 1%;
	padding-right: 1%;
}

.box{
	padding-top: 1.5%;
	padding-bottom: 1.5%;
}
.box-title{
	width: 100%;
	height: 30px;
	padding: 2%;
	color: #283252;
	font-weight: 600;
}

#fullwidth{
	min-height: 300px;
	background-color: #fff;
	box-shadow: 0px 1px 22px -8px #607D8B;
	border: 1px solid #c2c2c2;
	padding: 1.5%;
}
#fullwidth2{
	min-height: 300px;
	background-color: #fff;
	box-shadow: 0px 1px 22px -8px #607D8B;
	border: 1px solid #c2c2c2;
	padding: 1.5%;
}

#fullwidth-right{
	padding-left: 10px;
	padding-right: 10px;
}

.vue-table th .vs-table-text {
	font-size: 12px;
	font-weight: 600;
}

.vue-table .vs-table--tbody-table .tr-values td{
	font-size: 12px;
	font-weight: 400;
}


</style>

