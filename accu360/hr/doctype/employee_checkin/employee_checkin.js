// Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

daffy.ui.form.on('Employee Checkin', {
	setup: (frm) => {
		if(!frm.doc.time) {
			frm.set_value("time", daffy.datetime.now_datetime());
		}
	}
});

/*daffy.ui.form.on('Employee Checkin',  'refresh',  function(frm) {
    frm.add_custom_button(__('Check Checkins'), function(){
			daffy.call({
    			method: "accu360.hr.doctype.employee_checkin.employee_checkin.check_checkin",
    			callback: function(r) {
    			        for(var i = 0;i<r.message.length;i++){
    			        	if(r.message[i].user_id){
    			        		console.log("List of Employees : ",r.message[i].name+"-"+r.message[i].user_id);
								   /*	daffy.call({
								    method: "accu360.utilities.push_notification.no_employee_checkin.send_notification",
									args: {
										usr:r.message[i].user_id
									},
								    callback: function(r) {
								        console.log("Test");
								    }
								});
    			        	}	
        			    
    			        }
    			}
			});
        
    })
});*/
