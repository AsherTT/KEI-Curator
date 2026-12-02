import { useSyncExternalStore } from 'react'
import { X } from 'lucide-react'
import { authAdapter } from '@/api/auth'
import { Alert, AlertDescription } from '@/components/ui/alert'

export function SessionNotice() {
  const notice = useSyncExternalStore(authAdapter.subscribe, authAdapter.getSessionNotice)
  if (!notice) return null
  return <Alert data-session-notice="" className="border-slate-200 bg-slate-50 px-3 py-1">
    <AlertDescription className="flex items-center gap-2 text-xs text-slate-700">
      <p>{notice}</p>
      <button type="button" className="ml-auto grid size-8 shrink-0 place-items-center rounded-md hover:bg-slate-200"
        aria-label="关闭会话恢复提示" onClick={authAdapter.dismissSessionNotice}><X size={15} aria-hidden="true" /></button>
    </AlertDescription>
  </Alert>
}
