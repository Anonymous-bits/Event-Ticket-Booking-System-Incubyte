/** Persists the JWT access token between page reloads. */

const KEY = 'tickethub.token'

export const tokenStore = {
  get: () => localStorage.getItem(KEY),
  set: (token) => localStorage.setItem(KEY, token),
  clear: () => localStorage.removeItem(KEY),
}
