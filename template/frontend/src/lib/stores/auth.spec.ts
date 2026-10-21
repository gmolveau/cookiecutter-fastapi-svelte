import { describe, expect, it, vi } from 'vite-plus/test';

vi.mock('$lib/api/auth', async (importOriginal) => {
	const actual = await importOriginal<typeof import('$lib/api/auth')>();
	return {
		...actual,
		logout: vi.fn()
	};
});

import { createAuthStore } from './auth.svelte';

import type { UserResponse } from '$lib/types';

const aUser: UserResponse = { name: 'Alice', role: null } as UserResponse;

describe('createAuthStore', () => {
	it('starts loading and resolves to user when probe succeeds', async () => {
		const probe = vi.fn().mockResolvedValue(aUser);
		const auth = createAuthStore({ probe });

		expect(auth.status).toBe('loading');
		await auth.init();

		expect(auth.status).toBe('user');
		expect(auth.user?.name).toBe('Alice');
		expect(probe).toHaveBeenCalledOnce();
	});

	it('resolves to anon when probe returns null', async () => {
		const auth = createAuthStore({ probe: vi.fn().mockResolvedValue(null) });
		await auth.init();

		expect(auth.status).toBe('anon');
		expect(auth.user).toBeNull();
	});

	it('init runs the probe only once', async () => {
		const probe = vi.fn().mockResolvedValue(null);
		const auth = createAuthStore({ probe });

		await auth.init();
		await auth.init();
		await auth.init();

		expect(probe).toHaveBeenCalledOnce();
	});

	it('init re-probes after notifyUnauthorized', async () => {
		const probe = vi
			.fn()
			.mockResolvedValueOnce(aUser)
			.mockResolvedValueOnce({ name: 'Bob', role: 'admin' } as UserResponse);
		const auth = createAuthStore({ probe });
		await auth.init();

		auth.notifyUnauthorized();
		await auth.init();

		expect(probe).toHaveBeenCalledTimes(2);
		expect(auth.status).toBe('user');
		expect(auth.user?.name).toBe('Bob');
	});

	it('notifyUnauthorized moves any state to anon', async () => {
		const auth = createAuthStore({ probe: vi.fn().mockResolvedValue(aUser) });
		await auth.init();
		expect(auth.status).toBe('user');

		auth.notifyUnauthorized();

		expect(auth.status).toBe('anon');
		expect(auth.user).toBeNull();
	});

	it('logout resets to anon', async () => {
		const auth = createAuthStore({ probe: vi.fn().mockResolvedValue(aUser) });
		await auth.init();

		await auth.logout();

		expect(auth.status).toBe('anon');
	});
});
