import { useEffect, useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import './asset-workspace.css'

type Props = { title: string; subtitle?: ReactNode; busy?: boolean; onClose: () => void; children: ReactNode }

export function AssetInspector({ title, subtitle, busy = false, onClose, children }: Props) {
  const titleId = useId()
  const closeButton = useRef<HTMLButtonElement>(null)
  const [opener] = useState(() => document.activeElement)

  function close() {
    if (busy) return
    onClose()
    requestAnimationFrame(() => {
      if (opener instanceof HTMLElement && opener.isConnected && opener.getClientRects().length) opener.focus()
      else document.getElementById('asset-search')?.focus()
    })
  }

  useEffect(() => { closeButton.current?.focus({ preventScroll: true }) }, [])
  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key !== 'Escape' || event.defaultPrevented || document.querySelector('[role="dialog"]')) return
      event.preventDefault()
      close()
    }
    document.addEventListener('keydown', onKeyDown)
    return () => document.removeEventListener('keydown', onKeyDown)
  })

  return <aside className="asset-inspector" aria-labelledby={titleId} aria-busy={busy}>
    <header className="asset-inspector-heading">
      <div><h3 id={titleId}>{title}</h3><div className="asset-inspector-subtitle">{subtitle}</div></div>
      <Button ref={closeButton} variant="ghost" size="icon" aria-label="关闭资料详情" disabled={busy} onClick={close}><X /></Button>
    </header>
    <div className="asset-inspector-content">{children}</div>
  </aside>
}
