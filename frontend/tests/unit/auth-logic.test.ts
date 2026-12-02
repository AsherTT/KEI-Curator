import assert from 'node:assert/strict'
import { test } from 'node:test'
import { evaluatePasswordStrength, sanitizeReturnTo, validateLoginInput, validateRegisterInput } from '../../src/features/auth/auth-logic.ts'

const valid = { name: '林', email: 'research@example.org', password: 'Study2026!' }

test('密码强度按四项独立条件计分，边界等级、颜色和中文提示一致', () => {
  for (const [password, score, label, tone] of [
    ['', 0, '请输入密码', '#b83b3b'], ['abc', 0, '较弱', '#b83b3b'], ['abcdefgh', 1, '较弱', '#b83b3b'],
    ['abcdefgA', 2, '中等', '#9c6316'], ['abcdefA1', 3, '较强', '#46566b'], ['abcdeA1!', 4, '强', '#1f7a55'],
  ] as const) {
    const strength = evaluatePasswordStrength(password)
    assert.deepEqual([strength.score, strength.label, strength.tone], [score, label, tone])
  }
  assert.deepEqual(evaluatePasswordStrength('A1!').checks, { length: false, mixedCase: false, digit: true, special: true })
  assert.equal(evaluatePasswordStrength('         ').checks.special, false)
})

test('登录校验包含空值、非法邮箱、短密码，允许邮箱去除首尾空格', () => {
  assert.deepEqual(Object.keys(validateLoginInput({ email: '', password: '' })), ['email', 'password'])
  assert.ok(validateLoginInput({ ...valid, email: 'foo @host.org' }).email)
  assert.ok(validateLoginInput({ ...valid, password: 'A1!q' }).password)
  assert.deepEqual(validateLoginInput({ ...valid, email: ' research@example.org ' }), {})
})

test('注册校验首错为姓名，长度和至少三分分别生效', () => {
  assert.deepEqual(Object.keys(validateRegisterInput({ name: '  ', email: '@', password: '' })), ['name', 'email', 'password'])
  assert.ok(validateRegisterInput({ ...valid, password: 'aA1!' }).password)
  assert.ok(validateRegisterInput({ ...valid, password: 'abcdefgh1' }).password)
  assert.deepEqual(validateRegisterInput({ ...valid, password: 'abcdefA1' }), {})
})

test('返回目标拒绝协议、双斜杠、反斜杠、控制字符、路径越界和编码分隔符', () => {
  for (const raw of [null, undefined, '', '//evil.com', 'https://evil.com', 'http://evil.com',
    'javascript:alert(1)', '/\\evil.com', '/\n/evil.com', '/portalized', '/login', '/portal/../login',
    '/portal/%2e%2e//evil.com', '/portal/%252f%252fevil.com', '/%5Cevil.com', ' /portal/assets']) {
    assert.equal(sanitizeReturnTo(raw), '/portal', String(raw))
  }
})

test('保留首页、Portal 路径与合法查询和片段', () => {
  for (const raw of ['/', '/#资料', '/portal', '/portal/assets?focus=search', '/portal/knowledge?q=a%2Fb#result']) {
    assert.equal(sanitizeReturnTo(raw), raw)
  }
})
