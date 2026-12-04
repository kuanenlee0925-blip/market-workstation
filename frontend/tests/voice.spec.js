import { test, expect } from '@playwright/test'

test.use({ launchOptions: { args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] } })

test('voice session failure releases the browser microphone and allows retry', async ({ page }) => {
  test.skip(process.env.SMOKE_TEST !== '1', 'Uses isolated SmokeTest services')
  await page.addInitScript(() => {
    const original = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices)
    navigator.mediaDevices.getUserMedia = async (...args) => {
      const stream = await original(...args)
      window.voiceTestTrack = stream.getAudioTracks()[0]
      return stream
    }
  })
  let calls = 0
  await page.route('**/api/audio/session', async route => {
    const { symbol, sdp } = route.request().postDataJSON()
    expect(symbol).toBe('AAPL')
    expect(sdp).toMatch(/^v=0/)
    expect(sdp).toContain('m=audio')
    calls++
    await route.fulfill({ status: 503, json: { detail: 'Controlled fixture: voice unavailable.' } })
  })
  await page.goto('/')
  for (let attempt = 0; attempt < 2; attempt++) {
    await page.getByRole('button', { name: 'Start live voice' }).click()
    await expect(page.getByRole('status').filter({ hasText: 'Controlled fixture: voice unavailable.' })).toBeVisible()
    expect(await page.evaluate(() => window.voiceTestTrack.readyState)).toBe('ended')
  }
  expect(calls).toBe(2)
})
