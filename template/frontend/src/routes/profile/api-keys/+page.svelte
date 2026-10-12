<script lang="ts">
	import { onMount } from 'svelte';
	import { createApiKey, deleteApiKey, listApiKeys } from '$lib/api/api-keys';
	import * as m from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import type { ApiKeyResponse, ApiKeyCreateResponse } from '$lib/types';
	import { Button } from '$lib/components/ui/button';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import { Dialog, DialogContent, DialogDescription, DialogTitle } from '$lib/components/ui/dialog';
	import {
		AlertDialog,
		AlertDialogAction,
		AlertDialogCancel,
		AlertDialogContent,
		AlertDialogTitle
	} from '$lib/components/ui/alert-dialog';
	import {
		Table,
		TableBody,
		TableCell,
		TableHead,
		TableHeader,
		TableRow
	} from '$lib/components/ui/table';
	import { toast } from 'svelte-sonner';

	let keys = $state<ApiKeyResponse[]>([]);
	let loading = $state(true);

	let showCreateForm = $state(false);
	let newKeyName = $state('');
	let newKeyExpiresAt = $state('');
	let creating = $state(false);
	let createError = $state<string | null>(null);

	let revealedKey = $state<ApiKeyCreateResponse | null>(null);
	let copied = $state(false);

	let keyToRevoke = $state<ApiKeyResponse | null>(null);
	let revoking = $state(false);

	const ONE_YEAR_MS = 365 * 24 * 60 * 60 * 1000;
	const maxExpiryDate = new Date(Date.now() + ONE_YEAR_MS).toISOString().slice(0, 10);

	onMount(loadKeys);

	async function loadKeys() {
		loading = true;
		try {
			keys = await listApiKeys();
		} catch {
			toast.error(m.api_keys_load_error());
		} finally {
			loading = false;
		}
	}

	async function handleCreate(event: SubmitEvent) {
		event.preventDefault();
		creating = true;
		createError = null;
		try {
			const expiresAt = newKeyExpiresAt ? `${newKeyExpiresAt}T00:00:00` : null;
			revealedKey = await createApiKey(newKeyName, expiresAt);
			newKeyName = '';
			newKeyExpiresAt = '';
			showCreateForm = false;
			await loadKeys();
		} catch (err) {
			createError = err instanceof Error ? err.message : m.api_keys_create_error();
		} finally {
			creating = false;
		}
	}

	async function handleRevoke() {
		if (!keyToRevoke) return;
		revoking = true;
		try {
			await deleteApiKey(keyToRevoke.id);
			keyToRevoke = null;
			await loadKeys();
		} catch {
			toast.error(m.api_keys_revoke_error());
		} finally {
			revoking = false;
		}
	}

	async function copyKey() {
		if (!revealedKey) return;
		await navigator.clipboard.writeText(revealedKey.key);
		copied = true;
		toast.success(m.api_keys_copied());
	}

	function closeReveal() {
		revealedKey = null;
		copied = false;
	}

	function isExpired(key: ApiKeyResponse): boolean {
		return key.expires_at !== null && new Date(key.expires_at) <= new Date();
	}

	function formatDate(value: string | null): string {
		if (!value) return '—';
		return new Date(value).toLocaleDateString(getLocale());
	}
</script>

<div>
	<div class="mb-6 flex items-center justify-between">
		<h1 class="text-2xl font-semibold">{m.profile_nav_api_keys()}</h1>
		<Button onclick={() => (showCreateForm = true)}>{m.api_keys_new()}</Button>
	</div>

	<p class="mb-6 text-sm text-muted-foreground">
		{m.api_keys_description()}
	</p>

	{#if loading}
		<p class="text-sm text-muted-foreground">{m.common_loading()}</p>
	{:else if keys.length === 0}
		<p class="text-sm text-muted-foreground">{m.api_keys_empty()}</p>
	{:else}
		<div class="rounded-lg border">
			<Table>
				<TableHeader>
					<TableRow>
						<TableHead>{m.api_keys_table_name()}</TableHead>
						<TableHead>{m.api_keys_table_key()}</TableHead>
						<TableHead>{m.api_keys_table_created()}</TableHead>
						<TableHead>{m.api_keys_table_expires()}</TableHead>
						<TableHead>{m.api_keys_table_last_used()}</TableHead>
						<TableHead class="text-right">
							<span class="sr-only">{m.api_keys_table_actions()}</span>
						</TableHead>
					</TableRow>
				</TableHeader>
				<TableBody>
					{#each keys as key (key.id)}
						<TableRow>
							<TableCell class="font-medium">{key.name}</TableCell>
							<TableCell class="font-mono text-xs text-muted-foreground"
								>••••••••••••••••••••</TableCell
							>
							<TableCell class="text-muted-foreground">{formatDate(key.created_at)}</TableCell>
							<TableCell class="text-muted-foreground">
								{#if key.expires_at}
									{formatDate(key.expires_at)}
									{#if isExpired(key)}
										<span
											class="ml-1 rounded bg-destructive/10 px-1.5 py-0.5 text-xs font-medium text-destructive"
										>
											{m.api_keys_table_expired()}
										</span>
									{/if}
								{:else}
									{m.api_keys_no_expiry()}
								{/if}
							</TableCell>
							<TableCell class="text-muted-foreground">{formatDate(key.last_used_at)}</TableCell>
							<TableCell class="text-right">
								<Button
									variant="ghost"
									size="sm"
									class="text-destructive hover:text-destructive"
									onclick={() => (keyToRevoke = key)}
								>
									{m.api_keys_revoke()}
								</Button>
							</TableCell>
						</TableRow>
					{/each}
				</TableBody>
			</Table>
		</div>
	{/if}
</div>

<Dialog bind:open={showCreateForm}>
	<DialogContent>
		<DialogTitle>{m.api_keys_new()}</DialogTitle>
		<DialogDescription>{m.api_keys_description()}</DialogDescription>
		<form onsubmit={handleCreate}>
			<div class="mb-4">
				<Label for="key-name" class="mb-1">{m.api_keys_name_label()}</Label>
				<Input
					id="key-name"
					type="text"
					required
					maxlength={255}
					bind:value={newKeyName}
					placeholder={m.api_keys_name_placeholder()}
				/>
			</div>
			<div class="mb-4">
				<Label for="key-expiry" class="mb-1">{m.api_keys_expiry_label()}</Label>
				<Input id="key-expiry" type="date" bind:value={newKeyExpiresAt} max={maxExpiryDate} />
				<p class="mt-1 text-xs text-muted-foreground">{m.api_keys_expiry_hint()}</p>
			</div>
			{#if createError}
				<p class="mb-4 text-sm text-destructive">{createError}</p>
			{/if}
			<div class="flex justify-end gap-2">
				<Button type="button" variant="outline" onclick={() => (showCreateForm = false)}>
					{m.api_keys_cancel()}
				</Button>
				<Button type="submit" disabled={creating}>
					{creating ? m.api_keys_creating() : m.api_keys_create()}
				</Button>
			</div>
		</form>
	</DialogContent>
</Dialog>

<AlertDialog open={keyToRevoke !== null} onOpenChange={(open) => !open && (keyToRevoke = null)}>
	<AlertDialogContent>
		<AlertDialogTitle>
			{keyToRevoke
				? m.api_keys_revoke_confirm({ name: keyToRevoke.name })
				: m.api_keys_revoke_confirm({ name: '' })}
		</AlertDialogTitle>
		<div class="flex justify-end gap-2">
			<AlertDialogCancel disabled={revoking}>{m.api_keys_cancel()}</AlertDialogCancel>
			<AlertDialogAction
				disabled={revoking}
				class="bg-destructive text-white hover:bg-destructive/80"
				onclick={handleRevoke}
			>
				{m.api_keys_revoke()}
			</AlertDialogAction>
		</div>
	</AlertDialogContent>
</AlertDialog>

{#if revealedKey}
	<Dialog open={true} onOpenChange={(open) => !open && closeReveal()}>
		<DialogContent>
			<DialogTitle>{m.api_keys_reveal_title()}</DialogTitle>
			<DialogDescription>{m.api_keys_reveal_description()}</DialogDescription>
			<div class="mb-4 flex items-center gap-2">
				<code class="flex-1 overflow-x-auto rounded-md bg-muted px-3 py-2 text-sm break-all">
					{revealedKey.key}
				</code>
				<Button type="button" variant="outline" onclick={copyKey} class="shrink-0">
					{copied ? m.api_keys_copied() : m.api_keys_copy()}
				</Button>
			</div>
			<div class="flex justify-end">
				<Button onclick={closeReveal}>{m.api_keys_close()}</Button>
			</div>
		</DialogContent>
	</Dialog>
{/if}
