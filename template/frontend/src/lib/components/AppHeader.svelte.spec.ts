import { page } from 'vite-plus/test/browser';
import { describe, expect, it, vi } from 'vite-plus/test';
import { render } from 'vitest-browser-svelte';
import AppHeader from '$lib/components/AppHeader.svelte';
import { auth } from '$lib/stores/auth.svelte';
import { getMe } from '$lib/api/auth';

import type { UserResponse } from '$lib/types';

vi.mock('$lib/api/auth', () => ({
	getMe: vi.fn(),
	loginUrl: vi.fn(() => '/api/auth/login?next=/'),
	logout: vi.fn()
}));

const aUser: UserResponse = { name: 'Alice', role: null } as UserResponse;

describe('AppHeader login-state branches', () => {
	it('shows the user name when status is user', async () => {
		vi.mocked(getMe).mockResolvedValue(aUser);
		await auth.init();

		await render(AppHeader);

		const link = page.getByRole('link', { name: 'Alice' });
		await expect.element(link).toBeInTheDocument();
	});

	it('shows the login button when status is anon', async () => {
		auth.notifyUnauthorized();

		await render(AppHeader);

		const login = page.getByRole('link', { name: /log ?in/i });
		await expect.element(login).toBeInTheDocument();
	});
});
