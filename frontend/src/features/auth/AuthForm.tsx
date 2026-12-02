import { useState } from 'react'
import type { CSSProperties, FormEvent } from 'react'
import { Eye, EyeOff } from 'lucide-react'
import { Link, useNavigate } from 'react-router'
import { authAdapter, AuthCancelledError, AuthInputError } from '@/api/auth'
import { Field, FieldError, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import type { AuthErrors } from './auth-logic'
import { validateLoginInput, validateRegisterInput } from './auth-logic'
import { StrengthMeter } from './AuthMotion'

export type AuthMode = 'login' | 'register'
const row = (index: number) => ({ '--si': index } as CSSProperties)

export function AuthForm({ mode, returnTo, beginRequest, cancelRequest }: {
  mode: AuthMode; returnTo: string; beginRequest: () => AbortSignal; cancelRequest: () => void
}) {
  const register = mode === 'register'
  const navigate = useNavigate()
  const [password, setPassword] = useState('')
  const [visible, setVisible] = useState(false)
  const [forgot, setForgot] = useState(false)
  const [errors, setErrors] = useState<AuthErrors>({})
  const [message, setMessage] = useState('')
  const [pending, setPending] = useState<AbortSignal | null>(null)
  const busy = pending !== null && !pending.aborted
  const fields: (keyof AuthErrors)[] = register ? ['name', 'email', 'password'] : ['email', 'password']
  const labels = { name: '姓名或研究组代号', email: '账号邮箱', password: register ? '设置密码' : '密码' }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const signal = beginRequest()
    const form = event.currentTarget
    const data = new FormData(form)
    const input = { name: String(data.get('name') ?? ''), email: String(data.get('email') ?? ''), password: String(data.get('password') ?? '') }
    function invalid(next: AuthErrors) {
      setErrors(next)
      const first = form.elements.namedItem(fields.find(field => next[field])!)
      if (first instanceof HTMLElement) first.focus()
      form.classList.remove('auth-shake')
      void form.offsetWidth
      form.classList.add('auth-shake')
    }
    setMessage('')
    const next = register ? validateRegisterInput(input) : validateLoginInput(input)
    if (Object.keys(next).length) { invalid(next); return }
    setPending(signal)
    try {
      if (register) await authAdapter.register(input, { signal })
      else await authAdapter.login(input, { signal })
      if (!signal.aborted && form.isConnected && form.closest('[role="tabpanel"]')?.getAttribute('data-state') === 'active') {
        navigate(returnTo, { replace: true })
      }
    } catch (error) {
      if (signal.aborted || error instanceof AuthCancelledError) return
      if (error instanceof AuthInputError) invalid(error.fields)
      else setMessage(globalThis.crypto?.subtle
        ? '无法保存或读取本机账号，请检查浏览器的站点存储权限后重试。'
        : '请在本机回环地址或 HTTPS 下使用账号功能。')
    } finally { setPending(current => current === signal ? null : current) }
  }

  return <form className="auth-form" noValidate onSubmit={submit} onAnimationEnd={event => {
    if (event.animationName === 'auth-shake') event.currentTarget.classList.remove('auth-shake')
  }}>
    <FieldGroup className="auth-fields">
      {fields.map((field, index) => {
        const id = mode + '-' + field
        const secret = field === 'password'
        return <Field key={field} className="auth-field auth-row" style={row(index)}>
          <div className="auth-label-line">
            <FieldLabel htmlFor={id}>{labels[field]}</FieldLabel>
            {secret && !register && <button type="button" className="auth-text-link" aria-expanded={forgot}
              aria-controls="auth-recovery" onClick={() => setForgot(!forgot)}>忘记密码？</button>}
          </div>
          <div className="auth-input-wrap">
            <Input id={id} name={field} type={secret ? (visible ? 'text' : 'password') : field === 'email' ? 'email' : 'text'}
              autoComplete={secret ? (register ? 'new-password' : 'current-password') : field === 'email' ? 'username' : 'name'}
              required aria-invalid={Boolean(errors[field])} aria-describedby={errors[field] ? id + '-error' : undefined}
              placeholder={field === 'name' ? '例如：林知行' : field === 'email' ? 'name@organization.org' : register ? '至少 8 位，强度达到 3 / 4' : '输入密码'}
              onChange={event => {
                if (secret && register) setPassword(event.target.value)
                if (errors[field]) setErrors(previous => ({ ...previous, [field]: undefined }))
              }} />
            {secret && <button className="auth-eye" type="button" aria-label="显示密码" aria-pressed={visible}
              onClick={() => setVisible(!visible)}>{visible ? <EyeOff size={17} /> : <Eye size={17} />}</button>}
          </div>
          {errors[field] && <FieldError id={id + '-error'}>{errors[field]}</FieldError>}
          {secret && !register && <p id="auth-recovery" className="auth-recovery" hidden={!forgot}>
            账号凭据保存在此浏览器。本机单人模式支持直接进入工作台，邮件找回需等待团队认证接入。
          </p>}
        </Field>
      })}
      {register && <div className="auth-row" style={row(3)}><StrengthMeter password={password} /></div>}
      {message && <p className="auth-problem" role="alert">{message}</p>}
      <div className="auth-row" style={row(register ? 4 : 2)}>
        <button type="submit" className="auth-cta" disabled={busy}>{busy ? '正在处理…' : register ? '创建个人资料空间' : '进入工作台'}</button>
      </div>
    </FieldGroup>
    <div className="auth-foot auth-row" style={row(register ? 5 : 3)}>{register
      ? '空间凭据仅保存于此浏览器'
      : <Link className="auth-text-link" to={returnTo} onClick={cancelRequest}>以本机单人模式直接进入工作台</Link>}</div>
  </form>
}
