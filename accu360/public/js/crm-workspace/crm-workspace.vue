<template>
	<div>
		<HelloWorld />
		
	</div>
</template>

<script>
import HelloWorld from "./components/HelloWorld.vue";


export default {
	components: { HelloWorld }
};
</script>

<style scoped>
@import "/assets/daffy/node_modules/vuesax/dist/vuesax.css";
@import "/assets/daffy/node_modules/material-icons/iconfont/material-icons.css";
@import url('https://fonts.googleapis.com/css?family=Lato:400,700');

body {
  font-family: 'Lato', sans-serif;
}

</style>
