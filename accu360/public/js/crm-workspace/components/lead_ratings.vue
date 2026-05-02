<template>

 

  <div class="event">
	
	<h3 style="color: #3b3b3b;">Lead ID: {{ lead }}</h3>
	 

  </div>

</template>

<script>
export default {

  props: ["lead"],
  data(){
    return {
      popupActivo:false,
    }
  }
}
</script>
