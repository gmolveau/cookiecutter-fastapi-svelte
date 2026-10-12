import { API_URL, api } from '$lib/api/client';

import type { UserResponse } from '$lib/types';

export async function getMe(): Promise<UserResponse | null> {
	if (!document.cookie.split(';').some((c) => c.trim().startsWith('has_session='))) return null;
	try {
		const res = await api.GET('/api/auth/me');
		if (res.error || !res.response.ok) return null;
		return res.data;
	} catch {
		return null;
	}
}

export function loginUrl(path = '/'): string {
	return `${API_URL}/auth/login?next=${encodeURIComponent(window.location.origin + path)}`;
}

export async function logout(): Promise<void> {
	await api.GET('/api/auth/logout');
}
