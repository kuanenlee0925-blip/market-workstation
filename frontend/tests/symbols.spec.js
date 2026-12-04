import {test,expect} from '@playwright/test'

test('NVIDIA and TSMC watchlist, search, selector and chart fixture delivery',async({page})=>{
 test.skip(process.env.SMOKE_TEST !== '1','Uses isolated synthetic SmokeTest services')
 const errors=[];page.on('pageerror',error=>errors.push(error.message))
 await page.goto('/')
 await expect(page.locator('.watch-row')).toHaveCount(6)
 await expect(page.locator('.watchlist .counter')).toHaveText('06')
 await page.getByLabel('Search markets').fill('NVIDIA')
 await expect(page.locator('.watch-row')).toHaveCount(1)
 await page.locator('.watch-row').click()
 await expect(page.getByRole('heading',{name:'NVIDIA Corporation',exact:true})).toBeVisible()
 await page.getByLabel('Search markets').fill('')
 for(const [symbol,price] of [['NVDA',200],['TSM',300]]){
  await page.getByLabel('Market symbol').selectOption(symbol)
  const result=await page.request.post('/api/test/ingest',{data:[{payload:{id:symbol,time:Date.parse('2026-11-30T15:00:00Z'),price},received:Date.parse('2026-11-30T15:00:01Z')/1000}]})
  expect(result.ok()).toBeTruthy()
  await expect(page.getByTestId('inspected-close')).toHaveText(`C ${price.toFixed(2)}`)
 }
 await expect(page.getByRole('heading',{name:'TSMC',exact:true})).toBeVisible()
 await page.getByLabel('Search markets').fill('TSMC')
 await expect(page.locator('.watch-row')).toHaveCount(1)
 expect(errors).toEqual([])
})
