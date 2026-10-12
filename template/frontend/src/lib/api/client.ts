import { goto } from '$app/navigation';
import { resolve } from '$app/paths';
import { env } from '$env/dynamic/public';
import createClient from 'openapi-fetch';
import { toast } from 'svelte-sonner';
import type { paths } from '$lib/types/schema';

export const API_URL = env.PUBLIC_API_URL ?? '/api';

const API_BASE = API_URL.endsWith('/api') ? API_URL.slice(0, -4) : API_URL;

export const api = createClient<paths>({ baseUrl: API_BASE, credentials: 'include' });

api.use({
	onResponse({ response }) {
		if (response.status === 401) {
			toast.error('Your session has expired. Please log in again.');
			// Dynamic import keeps client.ts and the auth store out of a module cycle.
			void import('$lib/stores/auth.svelte').then(({ auth }) => auth.notifyUnauthorized());
			void goto(resolve('/'));
		}
	}
});
