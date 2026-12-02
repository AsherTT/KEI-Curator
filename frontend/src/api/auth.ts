import { validateLoginInput, validateRegisterInput } from '../features/auth/auth-logic.ts'
import type { AuthErrors } from '../features/auth/auth-logic.ts'

export type AuthUser = { name: string; email: string }
export type AuthSession = { user: AuthUser }
export type LoginPayload = { email: string; password: string }
export type RegisterPayload = LoginPayload & { name: string }
type AuthOptions = { signal?: AbortSignal }

// M7 can supply an API-backed implementation with the same session snapshot and notifications.
export interface AuthAdapter {
  register(input: RegisterPayload, options?: AuthOptions): Promise<AuthSession>
  login(input: LoginPayload, options?: AuthOptions): Promise<AuthSession>
  signOut(): Promise<void>
  logout(): Promise<void>
  getSession(): AuthSession | null
  getSessionNotice(): string | null
  dismissSessionNotice(): void
  subscribe(listener: () => void): () => void
}

export class AuthCancelledError extends Error {
  constructor() {
    super('本次认证请求已取消或被更新的会话取代。')
    this.name = 'AuthCancelledError'
  }
}

export class AuthInputError extends Error {
  readonly fields: AuthErrors

  constructor(fields: AuthErrors) {
    super(Object.values(fields)[0])
    this.fields = fields
  }
}

const sessionKey = 'kei.auth.v1.session'
const sessionNoticeKey = 'kei.auth.v1.session_notice'
const accountKey = (email: string) => 'kei.auth.v1.account.' + email.trim().toLowerCase()
const duplicateEmail = () => new AuthInputError({ email: '这个邮箱已在本机注册，请直接登录。' })
const hex = (bytes: Uint8Array) => Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('')

async function hashPassword(salt: string, password: string) {
  if (!globalThis.crypto?.subtle) throw new Error('请在本机回环地址或 HTTPS 下使用账号功能。')
  const bytes = new TextEncoder().encode(salt + ':' + password)
  return hex(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)))
}

type LocalStorage = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>

export function createLocalAuthAdapter(
  storage: () => LocalStorage = () => window.localStorage,
  digest: (salt: string, password: string) => Promise<string> = hashPassword,
  noticeStorage: () => LocalStorage = () => window.sessionStorage,
): AuthAdapter {
  const listeners = new Set<() => void>()
  let cachedRaw: string | null = null
  let cachedSession: AuthSession | null = null
  let sessionNotice: string | null = null
  let sessionEpoch = 0
  const pendingRequests = new Set<(event: StorageEvent) => void>()

  try { sessionNotice = noticeStorage().getItem(sessionNoticeKey) }
  catch { /* Tab storage can be unavailable. */ }

  function setSessionNotice(notice: string | null) {
    sessionNotice = notice
    try {
      if (notice === null) noticeStorage().removeItem(sessionNoticeKey)
      else noticeStorage().setItem(sessionNoticeKey, notice)
    } catch { /* Keep the in-memory notice when tab storage is read-only or unavailable. */ }
  }

  function notify() { for (const listener of listeners) listener() }
  function onStorage(event: StorageEvent) {
    const sessionChanged = event.key === null || event.key === sessionKey
    if (sessionChanged) sessionEpoch++
    for (const pending of pendingRequests) pending(event)
    if (sessionChanged) notify()
  }

  // In-flight operations also observe other tabs while no UI is subscribed.
  function syncStorageListener() {
    if (typeof window === 'undefined') return
    if (listeners.size || pendingRequests.size) window.addEventListener('storage', onStorage)
    else window.removeEventListener('storage', onStorage)
  }

  async function runRequest(options: AuthOptions | undefined, run: (check: () => void) => Promise<AuthSession>, newAccount?: string) {
    const startEpoch = sessionEpoch
    if (options?.signal?.aborted) throw new AuthCancelledError()
    const initialRaw = storage().getItem(sessionKey)
    let finished = false
    let onChange!: (event: StorageEvent) => void
    const externalChange = new Promise<never>((_, reject) => {
      onChange = event => {
        if (options?.signal?.aborted || startEpoch !== sessionEpoch) reject(new AuthCancelledError())
        // Another tab publishes its account before its session. A confirmed email
        // conflict settles this registration while the original epoch is still current.
        else if (newAccount && event.key === newAccount && event.newValue !== null) {
          try { if (storage().getItem(newAccount) !== null) reject(duplicateEmail()) }
          catch (error) { reject(error) }
        }
      }
    })
    pendingRequests.add(onChange)
    syncStorageListener()
    function check() {
      if (finished || options?.signal?.aborted || startEpoch !== sessionEpoch) throw new AuthCancelledError()
      // A remote write can already be visible before its storage event is delivered.
      if (storage().getItem(sessionKey) !== initialRaw) {
        if (newAccount && storage().getItem(newAccount) !== null) throw duplicateEmail()
        throw new AuthCancelledError()
      }
    }
    try {
      const operation = run(check).catch(error => { check(); throw error })
      return await Promise.race([operation, externalChange])
    } finally {
      finished = true
      pendingRequests.delete(onChange)
      syncStorageListener()
    }
  }

  function startSession(user: AuthUser, check: () => void) {
    const session = { user: { name: user.name, email: user.email } }
    const raw = JSON.stringify(session)
    check()
    storage().setItem(sessionKey, raw)
    sessionEpoch++
    setSessionNotice(null)
    cachedRaw = raw
    cachedSession = session
    notify()
    return session
  }

  async function signOut() {
    sessionEpoch++
    storage().removeItem(sessionKey)
    cachedRaw = cachedSession = null
    notify()
  }

  function getSession(): AuthSession | null {
    let raw: string | null
    try { raw = storage().getItem(sessionKey) } catch { return null }
    if (raw === cachedRaw) return cachedSession
    cachedRaw = raw
    cachedSession = null
    if (raw === null) return null
    try {
      const user = JSON.parse(raw)?.user
      if (typeof user?.email === 'string' && user.email.trim() && typeof user.name === 'string' && user.name.trim()) {
        cachedSession = { user: { email: user.email, name: user.name } }
        if (sessionNotice !== null) setSessionNotice(null)
        return cachedSession
      }
    } catch { /* Invalid JSON and invalid session shapes use the same recovery. */ }
    sessionEpoch++
    try {
      const db = storage()
      if (db.getItem(sessionKey) !== raw) return getSession()
      db.removeItem(sessionKey)
      cachedRaw = null
      setSessionNotice('检测到本地会话记录已损坏，已重置为本机单人模式，请按需重新登录。')
    } catch {
      setSessionNotice('本地会话记录已损坏，当前使用本机单人模式。浏览器无法清理该记录，请按需重新登录。')
    }
    // React may read a snapshot during render. Publish recovery after that read.
    queueMicrotask(notify)
    return null
  }

  return {
    register: (input, options) => runRequest(options, async check => {
      const errors = validateRegisterInput(input)
      if (Object.keys(errors).length) throw new AuthInputError(errors)
      const email = input.email.trim().toLowerCase()
      const user = { name: input.name.trim(), email }
      const key = accountKey(email)
      const salt = hex(crypto.getRandomValues(new Uint8Array(16)))
      const hash = await digest(salt, input.password)
      check()
      function save() {
        const db = storage()
        if (db.getItem(key) !== null) throw duplicateEmail()
        check()
        db.setItem(key, JSON.stringify({ ...user, salt, hash }))
        try { return startSession(user, check) }
        catch (error) { db.removeItem(key); throw error }
      }
      // Serialize the duplicate check and writes across tabs on the same origin.
      return globalThis.navigator?.locks ? navigator.locks.request(key, { signal: options?.signal }, async () => save()) : save()
    }, accountKey(input.email)),
    login: (input, options) => runRequest(options, async check => {
      const errors = validateLoginInput(input)
      if (Object.keys(errors).length) throw new AuthInputError(errors)
      const email = input.email.trim().toLowerCase()
      const raw = storage().getItem(accountKey(email))
      const account = raw && JSON.parse(raw)
      const hash = account && await digest(account.salt, input.password)
      if (!account || account.hash !== hash) {
        throw new AuthInputError({ password: '邮箱或密码不正确，请重新输入。' })
      }
      return startSession({ name: account.name, email }, check)
    }),
    signOut,
    logout: signOut,
    getSession,
    getSessionNotice() { getSession(); return sessionNotice },
    dismissSessionNotice() {
      if (sessionNotice) { setSessionNotice(null); notify() }
    },
    subscribe(listener) {
      listeners.add(listener)
      syncStorageListener()
      return () => {
        listeners.delete(listener)
        syncStorageListener()
      }
    },
  }
}

export const localAuthAdapter = createLocalAuthAdapter()
export const authAdapter: AuthAdapter = localAuthAdapter
