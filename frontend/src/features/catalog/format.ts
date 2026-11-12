import type { VersionRead } from '../../api/client';

export const statusNames: Record<VersionRead['status'], string> = {
  ready: '待发布',
  quarantined: '已隔离',
  published: '已发布',
  withdrawn: '已撤回',
};

export function formatDate(value: string | null | undefined): string {
  if (!value) return '未记录';
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? '日期无效'
    : new Intl.DateTimeFormat('zh-CN', { dateStyle: 'medium', timeStyle: 'short' }).format(date);
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KiB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MiB`;
}
