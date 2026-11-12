import { test } from 'node:test'
import assert from 'node:assert/strict'
import { api, ApiError, fileBlob } from '../../src/api/client.ts'
import type { VersionRead } from '../../src/api/client.ts'

const content = new TextEncoder().encode('高质量数据需要可追溯的版本。')
const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', content)), byte => byte.toString(16).padStart(2, '0')).join('')
const version: VersionRead = {
  id: '37dd38d2-55a4-4607-bd53-72097cbfe263', asset_id: 'bc743e12-08f7-4529-8970-5e6a2121d101',
  number: 1, content_sha256: hash, byte_size: content.byteLength,
  original_filename: '版本.txt', media_type: 'text/plain', upstream_version: null,
  source_published_at: null, acquired_at: '2026-11-10T00:00:00Z',
  quality: { rule_version: 'm1-basic-4', passed: true, checks: [], scope: '基础完整性检查' },
  status: 'published', download_allowed: true,
}

test('页面旧的禁止状态不会阻止服务端已允许的文件请求', async context => {
  const fetch = context.mock.method(globalThis, 'fetch', async () => new Response(content, { headers: { 'X-Content-SHA256': hash } }))
  assert.equal(await (await fileBlob({ ...version, download_allowed: false })).text(), new TextDecoder().decode(content))
  assert.equal(fetch.mock.callCount(), 1)
})

test('页面旧许可不能越过服务器实时拒绝，也不把错误保存为文件', async context => {
  context.mock.method(globalThis, 'fetch', async () => Response.json({ detail: '该版本当前不允许下载。' }, { status: 409 }))
  await assert.rejects(fileBlob(version), (error: unknown) => error instanceof ApiError && error.message.includes('不允许下载'))
})

test('真实文件须通过长度、响应版本和内容摘要核对', async context => {
  context.mock.method(globalThis, 'fetch', async () => new Response(content, { headers: { 'X-Content-SHA256': hash, 'Content-Type': 'text/plain' } }))
  assert.equal(await (await fileBlob(version)).text(), new TextDecoder().decode(content))
})

test('长度相同但内容被改变时停止预览或保存', async context => {
  const tampered = content.slice()
  tampered[0] ^= 1
  context.mock.method(globalThis, 'fetch', async () => new Response(tampered, { headers: { 'X-Content-SHA256': hash } }))
  await assert.rejects(fileBlob(version), (error: unknown) => error instanceof ApiError && error.message.includes('校验失败'))
})

test('版本响应缺失校验标记时停止获取', async context => {
  context.mock.method(globalThis, 'fetch', async () => new Response(content))
  await assert.rejects(fileBlob(version), (error: unknown) => error instanceof ApiError && error.status === 503)
})

test('导入空的可选字段不会变为undefined字符串，二进制与幂等键原样发送', async context => {
  const file = new File([content], '版本.txt')
  context.mock.method(globalThis, 'fetch', async (input: string, init: RequestInit) => {
    const url = new URL(input, 'http://127.0.0.1')
    assert.equal(url.searchParams.get('filename'), file.name)
    assert.equal(url.searchParams.has('source_published_at'), false)
    assert.equal(url.searchParams.has('upstream_version'), false)
    assert.equal(init.body, file)
    assert.equal(new Headers(init.headers).get('Idempotency-Key'), 'test-retry-1')
    return Response.json(version, { status: 201 })
  })
  await api.importVersion(version.asset_id, file, { upstream_version: undefined, source_published_at: undefined }, 'test-retry-1')
})

test('校验错误数组显示为可处理错误', async context => {
  context.mock.method(globalThis, 'fetch', async () => Response.json({ detail: [null, { msg: '需要许可' }] }, { status: 422 }))
  await assert.rejects(api.createSource({ name: '来源', approved_for_use: false }), (error: unknown) => error instanceof ApiError && error.message.includes('需要许可'))
})
