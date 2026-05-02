daffy.pages['welcome-to-accu360'].on_page_load = function(wrapper) {
	var parent = $('<div class="welcome-to-accu360"></div>').appendTo(wrapper);

	parent.html(daffy.render_template("welcome_to_accu360", {}));

	parent.find(".video-placeholder").on("click", function() {
		window.accu360_welcome_video_started = true;
		parent.find(".video-placeholder").addClass("hidden");
		parent.find(".embed-responsive").append('<iframe class="embed-responsive-item video-playlist" src="https://www.youtube.com/embed/xiwHKDIRxDU" allowfullscreen></iframe>')
	});

	// pause video on page change
	$(document).on("page-change", function() {
		if (window.accu360_welcome_video_started && parent) {
			parent.find(".video-playlist").each(function() {
				this.contentWindow.postMessage('{"event":"command","func":"' + 'pauseVideo' + '","args":""}', '*');
			});
		}
	});
}
