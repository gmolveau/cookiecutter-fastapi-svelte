<script lang="ts">
	import * as m from '$lib/paraglide/messages';
	import { loginUrl } from '$lib/api/auth';
	import { Button } from '$lib/components/ui/button';

	const glyph = 'h-8 w-8 text-primary';
</script>

<div class="text-center">
	<div
		class="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-full bg-muted text-muted-foreground"
	>
		<svg class={glyph} fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
			<path
				stroke-linecap="round"
				stroke-linejoin="round"
				d="M21.75 6.75v10.5a2.25 2.25 0 0 1-2.25 2.25h-15a2.25 2.25 0 0 1-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25m19.5 0v.243a2.25 2.25 0 0 1-1.07 1.916l-7.5 4.615a2.25 2.25 0 0 1-2.36 0L3.32 8.91a2.25 2.25 0 0 1-1.07-1.916V6.75"
			/>
		</svg>
	</div>

	<h1 class="text-2xl font-bold text-foreground">{m.email_not_verified_title()}</h1>
	<p class="mt-3 text-muted-foreground">
		{m.email_not_verified_body()}
	</p>

	<div class="mt-8">
		<!-- eslint-disable svelte/no-navigation-without-resolve -->
		<Button href={loginUrl('/')}>{m.email_not_verified_login()}</Button>
		<!-- eslint-enable svelte/no-navigation-without-resolve -->
	</div>
</div>
