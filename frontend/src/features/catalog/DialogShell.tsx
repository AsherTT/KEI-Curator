import { useState } from 'react';
import type { ReactNode } from 'react';
import { X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { cn } from '@/lib/utils';

type Props = {
  title: string;
  subtitle?: ReactNode;
  onClose: () => void;
  onEscapeKeyDown?: (event: KeyboardEvent) => void;
  busy?: boolean;
  className?: string;
  children: ReactNode;
};

export function DialogShell({ title, subtitle, onClose, onEscapeKeyDown, busy = false, className = '', children }: Props) {
  const [opener] = useState(() => document.activeElement);
  return <Dialog open onOpenChange={open => { if (!open && !busy) onClose(); }}>
    <DialogContent showCloseButton={false} aria-busy={busy} className={cn('max-h-[90svh] overflow-y-auto sm:max-w-4xl', className)}
      onEscapeKeyDown={event => { if (busy) event.preventDefault(); else onEscapeKeyDown?.(event); }}
      onInteractOutside={event => { if (busy) event.preventDefault(); }}
      onCloseAutoFocus={event => {
        event.preventDefault();
        if (opener instanceof HTMLElement && opener.isConnected) opener.focus();
      }}>
      <DialogHeader className="pr-10"><DialogTitle>{title}</DialogTitle><DialogDescription asChild><div className="flex flex-wrap gap-3">{subtitle || '核对资料、版本与来源。'}</div></DialogDescription></DialogHeader>
      <Button variant="ghost" size="icon" className="absolute top-3 right-3" aria-label="关闭" disabled={busy} onClick={() => { if (!busy) onClose(); }}><X /></Button>
      {children}
    </DialogContent>
  </Dialog>;
}
