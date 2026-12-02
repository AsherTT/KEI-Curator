import type { LoginPayload, RegisterPayload } from '../../api/auth.ts'

export type AuthErrors = Partial<Record<keyof RegisterPayload, string>>

export function evaluatePasswordStrength(password: string) {
  const checks = {
    length: password.length >= 8,
    mixedCase: /[a-z]/.test(password) && /[A-Z]/.test(password),
    digit: /\d/.test(password),
    special: /[^\p{L}\p{N}\s]/u.test(password),
  }
  const score = Object.values(checks).filter(Boolean).length
  const labels = [password ? '较弱' : '请输入密码', '较弱', '中等', '较强', '强']
  const tones = ['#b83b3b', '#b83b3b', '#9c6316', '#46566b', '#1f7a55']
  return { score, label: labels[score], tone: tones[score], checks }
}

export function validateLoginInput({ email, password }: LoginPayload): AuthErrors {
  const errors: AuthErrors = {}
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) errors.email = '请输入有效的账号邮箱。'
  if (!password) errors.password = '请输入密码。'
  else if (password.length < 8) errors.password = '密码至少需要 8 位。'
  return errors
}

export function validateRegisterInput(input: RegisterPayload): AuthErrors {
  const errors: AuthErrors = {}
  if (!input.name.trim()) errors.name = '请输入姓名或研究组代号。'
  Object.assign(errors, validateLoginInput(input))
  if (!errors.password && evaluatePasswordStrength(input.password).score < 3) {
    errors.password = '密码强度至少需要 3 / 4，请添加大小写组合、数字或符号。'
  }
  return errors
}

export function sanitizeReturnTo(raw: string | null | undefined): string {
  if (!raw || !raw.startsWith('/') || raw.startsWith('//') || raw.includes('\\') ||
      Array.from(raw).some(char => char.charCodeAt(0) < 32 || char.charCodeAt(0) === 127)) return '/portal'

  const path = raw.split(/[?#]/, 1)[0]
  if (path !== '/' && path !== '/portal' && !path.startsWith('/portal/')) return '/portal'
  if (/%(?:25|2f|5c|2e|0[0-9a-f]|1[0-9a-f]|7f)/i.test(path) || path.split('/').some(part => part === '.' || part === '..')) return '/portal'
  return raw
}
