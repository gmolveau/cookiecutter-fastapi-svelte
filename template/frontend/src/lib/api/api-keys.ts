import { api } from '$lib/api/client';
import type { ApiKeyResponse } from '$lib/types';

export async function listApiKeys(): Promise<ApiKeyResponse[]> {
	const res = await api.GET('/api/api-keys');
	if (res.error || !res.response.ok) throw new Error('Failed to load API keys');
	return res.data.api_keys;
}

export async function createApiKey(name: string, expiresAt: string | null) {
	const res = await api.POST('/api/api-keys', {
		body: { name, expires_at: expiresAt }
	});
	if (res.error || !res.response.ok) throw new Error('Failed to create API key');
	return res.data;
}

export async function deleteApiKey(id: number): Promise<void> {
	const res = await api.DELETE('/api/api-keys/{key_id}', {
		params: { path: { key_id: id } }
	});
	if (res.error || !res.response.ok) throw new Error('Failed to delete API key');
}
