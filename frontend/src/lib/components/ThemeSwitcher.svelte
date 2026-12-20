<script lang="ts">
	import * as m from '$lib/paraglide/messages';
	import { setMode, userPrefersMode } from 'mode-watcher';
	import { Button } from '$lib/components/ui/button';

	const options = [
		{ value: 'light' as const, label: m.theme_light },
		{ value: 'dark' as const, label: m.theme_dark }
	];
</script>

<div
	role="group"
	aria-label={m.profile_theme()}
	class="inline-flex gap-1 rounded-md border border-border bg-muted p-1"
>
	{#each options as option (option.value)}
		{@const active = option.value === userPrefersMode.current}
		<Button
			type="button"
			size="sm"
			variant={active ? 'outline' : 'ghost'}
			onclick={() => setMode(option.value)}
			aria-pressed={active}
		>
			{option.label()}
		</Button>
	{/each}
</div>
