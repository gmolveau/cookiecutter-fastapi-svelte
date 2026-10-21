import { page } from 'vite-plus/test/browser';
import { beforeEach, describe, expect, it, vi } from 'vite-plus/test';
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

/** Fresh session per test: the singleton only re-probes after a reset. */
async function bootstrapUser(role: string | null) {
	auth.notifyUnauthorized();
	vi.mocked(getMe).mockResolvedValue({ name: 'Alice', role } as UserResponse);
	await auth.init();
	expect(auth.status).toBe('user');
}

describe('AppHeader admin link visibility', () => {
	beforeEach(() => {
		auth.notifyUnauthorized();
	});

	it('shows the admin link for an admin user', async () => {
		await bootstrapUser('admin');

		await render(AppHeader);

		const link = page.getByRole('link', { name: /admin/i });
		await expect.element(link).toBeInTheDocument();
	});

	it('shows the admin link for a superadmin', async () => {
		await bootstrapUser('superadmin');

		await render(AppHeader);

		const link = page.getByRole('link', { name: /admin/i });
		await expect.element(link).toBeInTheDocument();
	});

	it('hides the admin link for a non-admin user', async () => {
		await bootstrapUser(null);

		await render(AppHeader);

		const link = page.getByRole('link', { name: /admin/i });
		await expect.element(link).not.toBeInTheDocument();
	});

	it('hides the admin link when anon', async () => {
		await render(AppHeader);

		const link = page.getByRole('link', { name: /admin/i });
		await expect.element(link).not.toBeInTheDocument();
	});
});

describe('AppHeader login-state branches', () => {
	it('shows the user name when status is user', async () => {
		await bootstrapUser(null);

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
