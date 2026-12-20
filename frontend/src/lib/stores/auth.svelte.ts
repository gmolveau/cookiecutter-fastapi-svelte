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
 * Probes once per boot; after `notifyUnauthorized()` / `logout()`, a new
 * `init()` re-probes (e.g. a promoted role shows at next boot). Stale sessions recover via `notifyUnauthorized()`
 * (called by the 401 interceptor in `client.ts`).
 */
export function createAuthStore({ probe = getMe }: AuthStoreDeps = {}) {
	let status = $state<AuthStatus>('loading');
	let user: UserResponse | null = $state(null);
	let needsProbe = $state(true);
	let probePromise: Promise<void> | null = null;

	return {
		get status(): AuthStatus {
			return status;
		},
		get user(): UserResponse | null {
			return user;
		},
		async init() {
			if (!needsProbe) return;
			probePromise ??= (async () => {
				user = await probe();
				status = user ? 'user' : 'anon';
				needsProbe = false;
			})()
				.catch(() => {
					user = null;
					status = 'anon';
				})
				.finally(() => {
					probePromise = null;
				});
			await probePromise;
		},
		notifyUnauthorized() {
			user = null;
			status = 'anon';
			needsProbe = true;
		},
		async logout() {
			await apiLogout();
			user = null;
			status = 'anon';
			needsProbe = true;
		}
	};
}

export const auth = createAuthStore();
