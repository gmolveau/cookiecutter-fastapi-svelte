<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import * as m from '$lib/paraglide/messages';
	import { Button } from '$lib/components/ui/button';
</script>

<div class="text-center">
	<p class="text-6xl font-bold text-muted-foreground/40">{page.status}</p>
	<h1 class="mt-4 text-2xl font-bold">
		{page.status === 404 ? m.error_404_title() : m.error_generic_title()}
	</h1>
	<p class="mt-3 text-muted-foreground">
		{page.status === 404 ? m.error_404_body() : m.error_generic_body()}
	</p>

	<div class="mt-8">
		<Button href={resolve('/')}>{m.error_back_home()}</Button>
	</div>
</div>
