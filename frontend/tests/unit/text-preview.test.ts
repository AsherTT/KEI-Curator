import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readTextPreview, TEXT_PREVIEW_BYTES } from '../../src/features/catalog/text-preview.ts'

for (const character of ['中', '😀']) {
  for (let remaining = 1; remaining < new TextEncoder().encode(character).length; remaining++) {
    test(`预览边界保留完整字符：${character}剩余${remaining}字节`, async () => {
      const prefix = 'a'.repeat(TEXT_PREVIEW_BYTES - remaining)
      assert.equal(await readTextPreview(new Blob([prefix, character, '后文'])), prefix)
    })
  }
}

test('恰好填满预览的完整中文字符和原文替换字符均保留', async () => {
  const content = 'a'.repeat(TEXT_PREVIEW_BYTES - 6) + '中�'
  assert.equal(await readTextPreview(new Blob([content])), content)
})

test('较短文本保留完整内容', async () => {
  assert.equal(await readTextPreview(new Blob(['中文与😀'])), '中文与😀')
})

test('真正非法的UTF-8字节拒绝预览，不伪装成原文替换字符', async () => {
  await assert.rejects(readTextPreview(new Blob([new Uint8Array([0xff])])), TypeError)
})
