export const TEXT_PREVIEW_BYTES = 64 * 1024

export async function readTextPreview(blob: Blob): Promise<string> {
  const prefix = await blob.slice(0, TEXT_PREVIEW_BYTES).arrayBuffer()
  // 截断预览时保留完整字符，舍弃末尾尚未读全的 UTF-8 字节。
  return new TextDecoder('utf-8', { fatal: true }).decode(prefix, { stream: blob.size > TEXT_PREVIEW_BYTES })
}
