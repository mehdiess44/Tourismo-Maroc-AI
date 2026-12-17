import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
const sizes = [
  [320, 568],
  [360, 800],
  [1244, 778],
  [375, 667],
  [390, 844],
  [430, 932],
  [768, 1024],
  [844, 390],
  [1024, 768],
  [1280, 720],
  [1440, 900],
  [1920, 1080],
];
const browser = await chromium.launch({
  channel: process.env.BROWSER || 'chrome',
  headless: true,
  args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'],
});
try {
  const page = await browser.newPage({
    locale: 'fr-FR',
    reducedMotion: 'reduce',
    viewport: { width: 1440, height: 900 },
  });
  page.setDefaultTimeout(10000);
  const issues = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error') issues.push(msg.text() + msg.location().url);
  });
  page.on('pageerror', (e) => issues.push(e.message));
  const click = (name) => page.getByRole('button', { name, exact: true }).click();
  const photo = process.env.POSITIVE_PHOTO || fileURLToPath(new URL('../src/assets/bab-mansour.jpg', import.meta.url));
  let count = 0;
  async function check(view) {
    const tree = await page.locator('main').ariaSnapshot();
    assert.match(tree, /heading .*\[level=1\]/);
    assert.match(tree, /button /);
    for (const zoom of [100, 200]) {
      await page.evaluate((z) => (document.documentElement.style.fontSize = z + '%'), zoom);
      for (const [width, height] of sizes) {
        await page.setViewportSize({ width, height });
        await page.evaluate(
          () =>
            new Promise((resolve) =>
              requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
            ),
        );
        if (view === 'carte') {
          await page.waitForTimeout(170);
          const overlap = await page.locator('.pin').evaluateAll((nodes) => {
            const rects = nodes.map((n) => n.getBoundingClientRect());
            return rects.some((a, i) =>
              rects.slice(i + 1).some((b) => Math.abs(a.x - b.x) < 43 && Math.abs(a.y - b.y) < 43),
            );
          });
          if (overlap) issues.push(['markers', width, zoom]);
        }
        const targets = await page.evaluate(() =>
          [
            ...document.querySelectorAll(
              'main button,main label:has(input[type=radio],input[type=checkbox]),main summary,main a,main select,main input:not([type=file],[type=checkbox],[type=radio])',
            ),
          ]
            .filter(
              (el) =>
                el.getClientRects().length &&
                (el.getBoundingClientRect().width < 44 || el.getBoundingClientRect().height < 44),
            )
            .map((el) => el.outerHTML.slice(0, 75)),
        );
        if (targets.length) issues.push(['targets', view, width, zoom, targets]);
        const overflow = await page.evaluate(() =>
          [
            ...document.querySelectorAll(
              'html,button,select,label,input,h1,p,summary,li,legend,img',
            ),
          ]
            .filter(
              (el) =>
                el.clientWidth &&
                !el.closest('.map') &&
                (el.scrollWidth > el.clientWidth + 2 ||
                  el.getBoundingClientRect().right > innerWidth + 1 ||
                  (el.tagName === 'IMG' && !el.naturalWidth)),
            )
            .map(
              (el) => el.tagName + ':' + el.className + ' ' + el.clientWidth + '/' + el.scrollWidth,
            ),
        );
        if (overflow.length) issues.push([view, width, zoom, overflow]);
        if (zoom === 100 && [390, 768, 1440].includes(width)) {
          await page.evaluate(() => window.scrollTo(0, 0));
          await page.screenshot({
            path: 'screenshots/' + view + '-' + width + '.jpg',
            quality: 84,
            fullPage: true,
          });
        }
        count++;
      }
    }
    await page.evaluate(() => (document.documentElement.style.fontSize = '100%'));
    await page.setViewportSize({ width: 1280, height: 720 });
    console.log(view, count, issues.slice(0, 3));
  }
  const base = process.env.BASE_URL || 'http://127.0.0.1:8317';
  await page.goto(base);
  await click('Identifier un monument');
  const health = await (await page.request.get(base + '/health')).json();
  assert.equal(health.vision?.classifier, 'ridge_clip_fusion');
  assert.equal(health.vision?.candidate_version, 'sha256:e089d4abcc7108e3e88278dbbed7ebef0797ff8b28c93ac5ea6e1d18a8e689bb');
  console.log('health', health.vision.classifier, health.vision.candidate_version);
  await page.locator('figure img').evaluate((img) => img.decode());
  await check('photo');
  await page.keyboard.press('Tab');
  assert.equal(await page.evaluate(() => document.activeElement.innerText), 'Prendre une photo');
  await page.locator('input[type=file]').setInputFiles(photo);
  const response = page.waitForResponse('**/recognitions');
  await click('Analyser la photo');
  const result = await (await response).json();
  console.log('recognition', result.status, result.candidates?.length);
  assert.equal(result.status, 'candidate');
  assert.deepEqual(result.candidates.map(({ id }) => id), ['bab-mansour']);
  await page.getByRole('heading', { name: 'Bab Mansour' }).waitFor();
  const title = await page.locator('.detail h1').boundingBox();
  assert(title && title.y < 400, 'Le titre de la fiche doit suivre la navigation');
  await check('fiche');
  await click('Préparer ma promenade');
  await page.getByLabel('Choisir une date et une heure').check();
  await page.locator('input[type=date]').fill('2026-12-23');
  await page.locator('input[type=time]').fill('10:00');
  await page.getByLabel('Histoire', { exact: true }).check();
  await page.getByLabel('2 h', { exact: true }).check();
  await check('preferences');
  const responseTrip = page.waitForResponse('**/itineraries');
  await click('Créer mon itinéraire');
  const route = await (await responseTrip).json();
  console.log('trip', route.status, route.minutes, route.steps?.length, route.meters);
  await page.locator('.pin').first().waitFor();
  await page.waitForLoadState('networkidle');
  await check('carte');
  await page.setViewportSize({ width: 390, height: 844 });
  await click('Masquer les étapes');
  assert(await page.locator('.stops').isHidden());
  await page.locator('.pin').first().click();
  await page.locator('.stops').waitFor();
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.locator('.step').nth(1).click();
  assert.equal(await page.locator('.pin[aria-pressed=true]').innerText(), '1');
  await page.locator('.pin').first().press('Enter');
  assert.equal(await page.locator('.step').first().getAttribute('aria-pressed'), 'true');
  await page.locator('li .link').nth(1).click();
  await click('Revenir au parcours');
  await click('Modifier ma promenade');
  await page.getByRole('button', { name: 'Créer mon itinéraire' }).waitFor();
  await click('Retour');
  await click('Préparer ma promenade');
  assert(await page.getByLabel('2 h', { exact: true }).isChecked());
  assert.equal(await page.locator('input[type=time]').inputValue(), '10:00');
  if (process.env.UNKNOWN_PHOTO) {
    await page.goto(base);
    await click('Identifier un monument');
    await page.locator('input[type=file]').setInputFiles(process.env.UNKNOWN_PHOTO);
    const unknownResponse = page.waitForResponse('**/recognitions');
    await click('Analyser la photo');
    const unknownResult = await (await unknownResponse).json();
    assert.equal(unknownResult.status, 'uncertain');
    assert.deepEqual(unknownResult.candidates, []);
    await page.getByText(/suffisamment de confiance/).waitFor();
    assert.equal(await page.locator('.detail h1').count(), 0);
    await page.locator('input[type=file]').setInputFiles({
      name: 'invalide.jpg',
      mimeType: 'image/jpeg',
      buffer: Buffer.from('JPEG invalide'),
    });
    await page.getByText(/Image illisible/).waitFor();
    console.log('unknown abstained; unreadable JPEG rejected');
  }
  const monuments = await (await page.request.get(base + '/catalog?kind=monument')).json();
  assert.equal(monuments.length, 8);
  for (const monument of monuments) {
    await page.goto(base);
    await click('Identifier un monument');
    await click('Explorer les monuments');
    await page.locator('.heritageCard').filter({ hasText: monument.name }).first().click();
    await page.getByRole('heading', { name: monument.name, exact: true }).waitFor();
  }
  console.log('eight monument sheets opened from catalog');
  // Separate simulation. Never mix the test response with the live run above.
  await page.goto(base);
  await click('Identifier un monument');
  await click('Prendre une photo');
  await click('Capturer');
  await page.getByRole('button', { name: 'Analyser la photo' }).waitFor();
  await page.locator('input[type=file]').setInputFiles(photo);
  await page.route('**/recognitions', (route) =>
    route.fulfill({
      json: {
        status: 'candidate',
        model_version: 'test',
        candidates: [{ id: 'bab-mansour', score: 0.87, rank: 1 }],
      },
    }),
  );
  await click('Analyser la photo');
  await page.getByRole('heading', { name: 'Bab Mansour' }).waitFor();
  await click('Préparer ma promenade');
  await page.getByLabel('Choisir une date et une heure').check();
  await page.locator('input[type=date]').fill('2026-12-23');
  await page.locator('input[type=time]').fill('10:00');
  await page.route('**/map', (route) =>
    route.fulfill({ json: { type: 'FeatureCollection', features: [] } }),
  );
  await click('Créer mon itinéraire');
  await page.getByText(/Carte indisponible/).waitFor();
  await page.locator('.step').nth(1).click();
  await click('Recommencer avec une nouvelle photo');
  await page.getByRole('button', { name: 'Prendre une photo' }).waitFor();
  console.log('simulated camera, single candidate, missing map, restart OK');
  console.log('checks', count, 'issues', JSON.stringify(issues));
  assert.equal(issues.length, 0);
} finally {
  await browser.close();
}
