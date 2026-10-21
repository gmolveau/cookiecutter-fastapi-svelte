<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { loginUrl } from '$lib/api/auth';
	import * as m from '$lib/paraglide/messages';
	import { auth } from '$lib/stores/auth.svelte';
	import { Button } from '$lib/components/ui/button';

	const adminHref = resolve('/admin' as Parameters<typeof resolve>[0]);
	const adminActive = $derived(page.url.pathname === adminHref);
	const isAdmin = $derived(auth.user?.role === 'admin' || auth.user?.role === 'superadmin');
</script>

<header class="border-b bg-card">
	<div class="mx-auto grid max-w-6xl grid-cols-3 items-center px-4 py-3">
		<div class="flex items-baseline gap-2">
			<a href={resolve('/')} class="text-xl font-bold tracking-tight text-foreground">[[ project_name ]]</a>
			<span class="text-xs text-muted-foreground">{__APP_VERSION__}</span>
		</div>

		<nav class="flex items-center justify-center gap-1">
			{#if isAdmin}
				<a
					href={adminHref}
					class="rounded-md px-3 py-1.5 text-sm font-medium transition-colors hover:bg-accent hover:text-accent-foreground
						{adminActive ? 'bg-accent text-accent-foreground' : 'text-muted-foreground'}"
				>
					{m.nav_admin()}
				</a>
			{/if}
		</nav>

		<div class="flex items-center justify-end gap-4">
			{#if auth.status === 'user' && auth.user}
				<a href={resolve('/profile')} class="text-sm text-muted-foreground hover:text-foreground">
					{auth.user.name}
				</a>
			{:else if auth.status === 'anon'}
				<!-- eslint-disable svelte/no-navigation-without-resolve -->
				<Button href={loginUrl('/')}>{m.nav_login()}</Button>
				<!-- eslint-enable svelte/no-navigation-without-resolve -->
			{/if}
		</div>
	</div>
</header>
