<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import LanguageSwitcher from '$lib/components/LanguageSwitcher.svelte';
	import ThemeSwitcher from '$lib/components/ThemeSwitcher.svelte';
	import { Button } from '$lib/components/ui/button';
	import {
		Card,
		CardContent,
		CardFooter,
		CardHeader,
		CardTitle,
		CardDescription
	} from '$lib/components/ui/card';
	import * as m from '$lib/paraglide/messages';
	import { auth } from '$lib/stores/auth.svelte';

	let loggingOut = $state(false);

	async function handleLogout() {
		loggingOut = true;
		await auth.logout();
		goto(resolve('/'));
	}
</script>

<div class="max-w-sm">
	{#if auth.status === 'user' && auth.user}
		<Card>
			<CardHeader>
				<CardTitle>{m.profile_title()}</CardTitle>
				<CardDescription>{auth.user.name}</CardDescription>
			</CardHeader>
			<CardContent>
				<dl class="space-y-4">
					<div>
						<dt class="text-xs font-medium tracking-wide text-muted-foreground uppercase">
							{m.profile_name()}
						</dt>
						<dd class="mt-1 text-sm">{auth.user.name}</dd>
					</div>
					{#if auth.user.role}
						<div>
							<dt class="text-xs font-medium tracking-wide text-muted-foreground uppercase">
								{m.profile_role()}
							</dt>
							<dd class="mt-1 text-sm">{auth.user.role}</dd>
						</div>
					{/if}
					<div>
						<dt class="text-xs font-medium tracking-wide text-muted-foreground uppercase">
							{m.profile_language()}
						</dt>
						<dd class="mt-1">
							<LanguageSwitcher />
						</dd>
					</div>
					<div>
						<dt class="text-xs font-medium tracking-wide text-muted-foreground uppercase">
							{m.profile_theme()}
						</dt>
						<dd class="mt-1">
							<ThemeSwitcher />
						</dd>
					</div>
				</dl>
			</CardContent>
			<CardFooter>
				<Button variant="destructive" onclick={handleLogout} disabled={loggingOut}>
					{loggingOut ? m.profile_logging_out() : m.profile_logout()}
				</Button>
			</CardFooter>
		</Card>
	{:else if auth.status === 'anon'}
		<p class="text-sm text-muted-foreground">{m.profile_not_logged_in()}</p>
	{:else}
		<p class="text-sm text-muted-foreground">{m.common_loading()}</p>
	{/if}
</div>
