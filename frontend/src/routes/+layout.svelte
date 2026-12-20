<script lang="ts">
	import './layout.css';
	import favicon from '$lib/assets/favicon.svg';
	import AppHeader from '$lib/components/AppHeader.svelte';
	import { Toaster } from '$lib/components/ui/sonner';
	import { auth } from '$lib/stores/auth.svelte';
	import { getLocale } from '$lib/paraglide/runtime';
	import { ModeWatcher } from 'mode-watcher';
	import { onMount } from 'svelte';

	let { children } = $props();

	// The paraglide server middleware no longer runs with the static/SPA setup.
	$effect(() => {
		document.documentElement.lang = getLocale();
	});

	onMount(() => {
		auth.init();
	});
</script>

<svelte:head><link rel="icon" href={favicon} /></svelte:head>

<ModeWatcher />
<div class="flex min-h-screen flex-col bg-background text-foreground">
	<AppHeader />
	<main class="mx-auto w-full max-w-6xl flex-1 px-4 py-12">
		{@render children()}
	</main>
</div>
<Toaster />
