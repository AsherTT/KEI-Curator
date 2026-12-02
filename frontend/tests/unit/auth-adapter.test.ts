import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { test } from 'node:test'
import { createLocalAuthAdapter } from '../../src/api/auth.ts'

function store() {
  const data = new Map<string, string>()
  return {
    data,
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => { data.set(key, value) },
    removeItem: (key: string) => { data.delete(key) },
  }
}
const input = { email: ' Team@Example.org ', name: ' 研究组 ', password: 'Example#2026' }
const user = { name: '研究组', email: 'team@example.org' }
const sessionKey = 'kei.auth.v1.session'

function deferredAuth() {
  const db = store()
  let gate: Promise<void> | undefined
  const adapter = createLocalAuthAdapter(() => db, async (salt, password) => {
    const pending = gate
    gate = undefined
    await pending
    return createHash('sha256').update(salt + ':' + password).digest('hex')
  })
  function holdNextDigest() {
    let release!: () => void
    gate = new Promise<void>(resolve => { release = resolve })
    return release
  }
  return { adapter, db, holdNextDigest }
}

test('先开始的慢登录不能覆盖随后注册的新账号或再次通知', async () => {
  const { adapter, holdNextDigest } = deferredAuth()
  await adapter.register(input)
  const observed: string[] = []
  adapter.subscribe(() => observed.push(adapter.getSession()!.user.email))
  const release = holdNextDigest()
  const old = adapter.login(input)
  const newer = await adapter.register({ ...input, email: 'new@example.org' })
  release()
  await assert.rejects(old, { name: 'AuthCancelledError' })
  assert.deepEqual(adapter.getSession(), newer)
  assert.deepEqual(observed, ['new@example.org'])
})

test('退出使在途登录过期，摘要放行后仍为本机模式', async () => {
  const { adapter, db, holdNextDigest } = deferredAuth()
  await adapter.register(input)
  const release = holdNextDigest()
  const old = adapter.login(input)
  await adapter.signOut()
  release()
  await assert.rejects(old, { name: 'AuthCancelledError' })
  assert.equal(db.getItem(sessionKey), null)
})

test('退出本机模式也会撤销尚在摘要阶段的注册', async () => {
  const { adapter, db, holdNextDigest } = deferredAuth()
  const release = holdNextDigest()
  const pending = adapter.register(input)
  await adapter.signOut()
  release()
  await assert.rejects(pending, { name: 'AuthCancelledError' })
  assert.equal(db.data.size, 0)
})

test('没有界面订阅时也处理跨标签事件，恢复相同会话内容不会唤回旧登录', async t => {
  const events = new EventTarget()
  const originalWindow = Object.getOwnPropertyDescriptor(globalThis, 'window')
  Object.defineProperty(globalThis, 'window', { configurable: true, value: events })
  t.after(() => {
    if (originalWindow) Object.defineProperty(globalThis, 'window', originalWindow)
    else Reflect.deleteProperty(globalThis, 'window')
  })
  const { adapter, db, holdNextDigest } = deferredAuth()
  await adapter.register(input)
  const original = db.getItem(sessionKey)!
  const release = holdNextDigest()
  const pending = adapter.login(input)
  db.removeItem(sessionKey)
  events.dispatchEvent(Object.assign(new Event('storage'), { key: sessionKey, newValue: null }))
  db.setItem(sessionKey, original)
  events.dispatchEvent(Object.assign(new Event('storage'), { key: sessionKey, newValue: original }))
  release()
  await assert.rejects(pending, { name: 'AuthCancelledError' })
  assert.equal(db.getItem(sessionKey), original)
})

test('中止在途登录或注册，均无存储写入和订阅通知', async () => {
  const { adapter, db, holdNextDigest } = deferredAuth()
  await adapter.register(input)
  await adapter.logout()
  const initial = [...db.data]
  let notifications = 0
  adapter.subscribe(() => { notifications++ })
  for (const method of ['login', 'register'] as const) {
    const release = holdNextDigest()
    const controller = new AbortController()
    const payload = method === 'login' ? input : { ...input, email: 'cancel@example.org' }
    const pending = adapter[method](payload, { signal: controller.signal })
    controller.abort()
    release()
    await assert.rejects(pending, { name: 'AuthCancelledError' })
    assert.deepEqual([...db.data], initial)
    assert.equal(notifications, 0)
  }
})

test('损坏的会话被清理，中文恢复提示可关闭并在成功认证后消失', async () => {
  const db = store()
  const adapter = createLocalAuthAdapter(() => db)
  for (const raw of ['{', '{"user":{}}', 'null', '', '{"user":{"name":" ","email":"a@b.c"}}']) {
    db.setItem(sessionKey, raw)
    assert.equal(adapter.getSession(), null)
    assert.equal(db.getItem(sessionKey), null)
    assert.match(adapter.getSessionNotice()!, /损坏.*本机/)
    adapter.dismissSessionNotice()
    assert.equal(adapter.getSessionNotice(), null)
  }
  db.setItem(sessionKey, '{')
  assert.ok(adapter.getSessionNotice())
  await adapter.register(input)
  assert.equal(adapter.getSessionNotice(), null)
  db.setItem(sessionKey, '{')
  assert.ok(adapter.getSessionNotice())
  await adapter.login(input)
  assert.equal(adapter.getSessionNotice(), null)
})

for (const action of ['dismissSessionNotice', 'login', 'register'] as const) {
  test(`未关闭的恢复提示在刷新后保留，${action} 后再次刷新仍已清除`, async () => {
    const db = store()
    const tab = store()
    const reload = () => createLocalAuthAdapter(() => db, undefined, () => tab)
    const portal = reload()
    if (action === 'login') await portal.register(input)
    db.setItem(sessionKey, '{')
    assert.equal(portal.getSession(), null)
    assert.equal(db.getItem(sessionKey), null)
    const notice = portal.getSessionNotice()
    assert.match(notice!, /损坏.*本机/)

    const authPage = reload()
    assert.equal(authPage.getSessionNotice(), notice)
    if (action === 'dismissSessionNotice') authPage.dismissSessionNotice()
    else await authPage[action](input)
    assert.equal(tab.data.size, 0)
    assert.equal(authPage.getSessionNotice(), null)
    assert.equal(reload().getSessionNotice(), null)
  })
}

test('清理损坏会话前若其他标签已写入合法会话，则保留并读取新会话', () => {
  const db = store()
  const valid = JSON.stringify({ user })
  db.setItem(sessionKey, '{')
  const adapter = createLocalAuthAdapter(() => ({
    ...db,
    getItem(key) {
      const raw = db.getItem(key)
      if (key === sessionKey && raw === '{') db.setItem(key, valid)
      return raw
    },
  }))
  assert.deepEqual(adapter.getSession(), { user })
  assert.equal(db.getItem(sessionKey), valid)
  assert.equal(adapter.getSessionNotice(), null)
})

test('损坏记录无法清除时仍可进入本机模式，关闭后不重复提示', () => {
  const db = store()
  db.setItem(sessionKey, '{')
  const readOnly = () => { throw new Error('read-only') }
  const adapter = createLocalAuthAdapter(
    () => ({ ...db, removeItem: readOnly }),
    undefined,
    () => ({ getItem: () => null, setItem: readOnly, removeItem: readOnly }),
  )
  assert.equal(adapter.getSession(), null)
  assert.match(adapter.getSessionNotice()!, /无法清理/)
  adapter.dismissSessionNotice()
  assert.equal(adapter.getSession(), null)
  assert.equal(adapter.getSessionNotice(), null)
})

test('注册即登录、邮箱去重、凭据验证、重新载入与登出，存储仅含加盐摘要与用户摘要', async () => {
  const db = store()
  const adapter = createLocalAuthAdapter(() => db)
  const observed: (string | null)[] = []
  const unsubscribe = adapter.subscribe(() => observed.push(adapter.getSession()?.user.email ?? null))
  assert.equal(adapter.getSession(), null)
  assert.deepEqual(await adapter.register(input), { user })
  assert.deepEqual(adapter.getSession(), { user })
  assert.equal(adapter.getSession(), adapter.getSession())
  await assert.rejects(adapter.register({ ...input, email: user.email }), /已在本机注册/)
  await adapter.logout()
  assert.equal(adapter.getSession(), null)
  await assert.rejects(adapter.login({ email: user.email, password: 'Incorrect!' }), /邮箱或密码不正确/)
  await assert.rejects(adapter.login({ ...input, email: 'other@example.org' }), /邮箱或密码不正确/)
  assert.equal(adapter.getSession(), null)
  await adapter.login(input)
  assert.deepEqual(createLocalAuthAdapter(() => db).getSession(), { user })
  assert.ok([...db.data].every(([key, value]) => key.startsWith('kei.auth.v1.') && !value.includes(input.password)))
  const record = JSON.parse(db.getItem('kei.auth.v1.account.' + user.email)!)
  assert.match(record.salt, /^[0-9a-f]{32}$/)
  assert.equal(record.hash, createHash('sha256').update(record.salt + ':' + input.password).digest('hex'))
  assert.deepEqual(JSON.parse(db.getItem('kei.auth.v1.session')!), { user })
  unsubscribe()
  await adapter.logout()
  assert.deepEqual(observed, [user.email, null, user.email])
  assert.equal(db.getItem('kei.auth.v1.session'), null)
})

test('并发注册同邮箱仅一次成功，相同密码的不同邮箱使用独立随机盐', async () => {
  const db = store()
  const adapter = createLocalAuthAdapter(() => db)
  const outcomes = await Promise.allSettled([adapter.register(input), adapter.register(input)])
  assert.equal(outcomes.filter(result => result.status === 'fulfilled').length, 1)
  await adapter.register({ ...input, email: 'other@example.org' })
  const one = JSON.parse(db.getItem('kei.auth.v1.account.team@example.org')!)
  const two = JSON.parse(db.getItem('kei.auth.v1.account.other@example.org')!)
  assert.notEqual(one.salt, two.salt)
  assert.notEqual(one.hash, two.hash)
})

test('直接调用适配器也拒绝非法输入，哈希失败不发布账号或会话', async () => {
  const db = store()
  const adapter = createLocalAuthAdapter(() => db, async () => { throw new Error('测试摘要不可用') })
  await assert.rejects(adapter.register({ ...input, name: ' ' }), /姓名/)
  await assert.rejects(adapter.login({ ...input, email: '' }), /邮箱/)
  await assert.rejects(adapter.register(input), /摘要不可用/)
  assert.equal(db.data.size, 0)
})

test('注册会话写入失败可安全重试，无法读取存储时 Portal 可按本机模式打开', async () => {
  const db = store()
  const adapter = createLocalAuthAdapter(() => ({
    ...db, setItem(key, value) {
      if (key === 'kei.auth.v1.session') throw new Error('quota')
      db.setItem(key, value)
    },
  }))
  await assert.rejects(adapter.register(input), /quota/)
  assert.equal(db.data.size, 0)
  const blocked = createLocalAuthAdapter(() => { throw new Error('disabled') })
  assert.equal(blocked.getSession(), null)
  db.setItem('kei.auth.v1.session', '{')
  assert.equal(adapter.getSession(), null)
  db.setItem('kei.auth.v1.session', '{"user":{}}')
  assert.equal(adapter.getSession(), null)
})
