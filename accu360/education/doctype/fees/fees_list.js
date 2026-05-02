daffy.listview_settings['Fees'] = {
	add_fields: ["grand_total", "outstanding_amount", "due_date", "grand_total_sales_invoice"],
	get_indicator: function(doc) {
		if(flt(doc.outstanding_amount)==0) {
			return [__("Paid"), "green", "outstanding_amount,=,0"];
		} 
		if (flt(doc.outstanding_amount) > 0 && flt(doc.grand_total_sales_invoice) > 0 && doc.due_date >= daffy.datetime.get_today()) {
			return [__("Unpaid"), "orange", "outstanding_amount,>,0|due_date,>,Today"];
		} 
		if (flt(doc.outstanding_amount) > 0 && doc.due_date < daffy.datetime.get_today()) {
			return [__("Overdue"), "red", "outstanding_amount,>,0|due_date,<=,Today"];
		}
		if (flt(doc.outstanding_amount) > 0 && flt(doc.grand_total_sales_invoice) == 0) {
			return [__("Not Billed"), "orange", "outstanding_amount,>,0"];
		}
	}
};