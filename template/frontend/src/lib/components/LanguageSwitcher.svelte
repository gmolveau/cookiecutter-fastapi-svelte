<script lang="ts">
	import * as m from '$lib/paraglide/messages';
	import { getLocale, locales, setLocale } from '$lib/paraglide/runtime';
	import {
		DropdownMenu as DropdownMenuRoot,
		DropdownMenuContent,
		DropdownMenuItem,
		DropdownMenuTrigger
	} from '$lib/components/ui/dropdown-menu';
	import { Button } from '$lib/components/ui/button';
	import GlobeIcon from '@lucide/svelte/icons/globe';

	const labels: Record<string, string> = {
		en: 'English',
		fr: 'Français'
	};

	let current = $derived(getLocale());
</script>

<DropdownMenuRoot>
	<DropdownMenuTrigger>
		{#snippet child({ props })}
			<Button {...props} variant="outline" size="sm" aria-label={m.profile_language()}>
				<GlobeIcon />
				{labels[current] ?? current.toUpperCase()}
			</Button>
		{/snippet}
	</DropdownMenuTrigger>
	<DropdownMenuContent>
		{#each locales as locale (locale)}
			<DropdownMenuItem
				onclick={() => setLocale(locale)}
				data-active={locale === current}
				class={locale === current ? 'bg-accent text-accent-foreground' : ''}
			>
				{labels[locale] ?? locale.toUpperCase()}
			</DropdownMenuItem>
		{/each}
	</DropdownMenuContent>
</DropdownMenuRoot>
