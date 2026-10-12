import { getMe, logout as apiLogout } from '$lib/api/auth';
import type { UserResponse } from '$lib/types';

/** The module's single interface: what components branch on. */
export type AuthStatus = 'loading' | 'anon' | 'user';

export interface AuthStoreDeps {
	/** Asked once per boot; resolves the session owner or null. */
	probe?: () => Promise<UserResponse | null>;
}

/**
 * One source of login truth. Components read `status` (`'loading'`, `'anon'`,
 * `'user'`) instead of hand-rolling `undefined`/`null` tri-state logic.
 * `has_session` peeking lives inside the probe; stale sessions recover via
 * `notifyUnauthorized()` (called by the 401 interceptor in `client.ts`).
 */
export function createAuthStore({ probe = getMe }: AuthStoreDeps = {}) {
	let status = $state<AuthStatus>('loading');
	let user: UserResponse | null = $state(null);

	return {
		get status(): AuthStatus {
			return status;
		},
		get user(): UserResponse | null {
			return user;
		},
		async init() {
			if (status !== 'loading') return;
			user = await probe();
			status = user ? 'user' : 'anon';
		},
		notifyUnauthorized() {
			user = null;
			status = 'anon';
		},
		async logout() {
			await apiLogout();
			user = null;
			status = 'anon';
		}
	};
}

export const auth = createAuthStore();
