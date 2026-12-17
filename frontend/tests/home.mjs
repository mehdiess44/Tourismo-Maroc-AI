import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
const browser = await chromium.launch({ channel: process.env.BROWSER || 'chrome', headless: true });
try {
  const page = await browser.newPage({ locale: 'fr-FR', reducedMotion: 'reduce' });
  page.setDefaultTimeout(7000);
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('response', (r) => {
    if (r.status() >= 400) errors.push(r.url());
  });
  await page.goto(process.env.BASE_URL || 'http://127.0.0.1:8317');
  const button = (name) => page.getByRole('button', { name, exact: true });
  await page.locator('.heritageCard').first().waitFor();
  async function check(view) {
    for (const [width, height] of [
      [1440, 900],
      [1244, 778],
      [1920, 1080],
      [768, 1024],
      [390, 844],
      [360, 800],
      [320, 568],
    ]) {
      await page.setViewportSize({ width, height });
      for (const zoom of [100, 200]) {
        const extra = await page.evaluate(async (zoom) => {
          document.documentElement.style.fontSize = zoom + '%';
          await document.fonts.ready;
          for (const img of document.images) {
            img.loading = 'eager';
            await img.decode();
          }
          return document.documentElement.scrollWidth - innerWidth;
        }, zoom);
        if (extra > 1) errors.push([view, width, zoom, extra]);
        if (zoom === 100 && [390, 1244].includes(width))
          await page.screenshot({
            path: 'screenshots/' + view + '-' + width + '.jpg',
            fullPage: true,
            quality: 86,
          });
      }
    }
    await page.evaluate(() => (document.documentElement.style.fontSize = '100%'));
  }
  await check('accueil');
  await button('Menu').click();
  await page.getByRole('link', { name: 'Artisanat', exact: true }).click();
  assert.equal(await page.evaluate(() => document.activeElement.id), 'artisanat');
  await page.locator('.faq summary').first().press('Enter');
  assert.equal(await page.locator('.faq details[open]').count(), 1);
  await button('Artisanat').click();
  await button('Voir tout le catalogue').click();
  assert.equal(await page.locator('.heritageCard').count(), 4);
  await button('Tout').click();
  assert.equal(await page.locator('.heritageCard').count(), 12);
  await check('catalogue');
  await page.locator('.heritageCard').last().click();
  await page.locator('.detail').waitFor();
  await button('Retour').click();
  await page.locator('.catalog').waitFor();
  await button('Tourismo-Maroc AI · Accueil').click();
  await page.locator('.planPreview select').selectOption('dar-jamai');
  await button('Personnaliser ma promenade').click();
  await page.locator('.origin select').waitFor();
  assert.equal(await page.locator('.origin select').inputValue(), 'dar-jamai');
  assert.deepEqual(errors, []);
  console.log('Accueil, catalogue, médias, FAQ, navigation, départ, 28 formats et zooms OK');
} finally {
  await browser.close();
}
