// Pass the contents to Playwright CLI run-code after opening the demo URL.
async page => {
  const cases = PHOTO_CASES;
  const passed = [];
  await page.goto(DEMO_URL);
  const nav = page.getByRole('navigation', {name:'Fonctions du guide'});
  const photo = page.locator('input[name=photo]');
  const tab = name => nav.getByRole('button', {name,exact:true}).click();
  const send = async path => {
    await photo.setInputFiles(path);
    const done = page.waitForResponse(res => res.url().endsWith('/recognitions'));
    await page.getByRole('button', {name:'Analyser la photo'}).click();
    return done;
  };
  for (const [width,height] of [[375,667],[390,844],[768,1024],[1366,768],[1920,1080]]) {
    await page.setViewportSize({width,height});
    for (const name of ['Catalogue','Identifier une photo','Créer une promenade']) {
      await tab(name);
      const actual = await page.evaluate(() => document.documentElement.scrollWidth);
      if (actual > width + 1) throw Error('Horizontal overflow ' + name + ' ' + width);
    }
    passed.push('Responsive ' + width + 'x' + height + ' (3 screens)');
  }
  await page.setViewportSize({width:390,height:844});
  for (const item of cases) {
    await tab('Catalogue');
    await tab('Identifier une photo');
    const res = await send(item.path);
    if (res.status() !== 200) throw Error('Recognition HTTP ' + res.status());
    const payload = await res.json();
    if (!item.label) {
      if (payload.status !== 'uncertain' || payload.candidates.length !== 0) throw Error(item.path);
      await page.getByText('Identification incertaine. Essayez une nouvelle photo du monument.').waitFor();
      if (await page.locator('button.candidate').count()) throw Error('Unexpected recognition in UI');
      passed.push('Abstention ' + item.kind);
      continue;
    }
    if (payload.candidates.length !== 1 || payload.candidates[0].id !== item.label) throw Error(item.path);
    await page.locator('button.candidate').click();
    await page.getByRole('button', {name:'Partir de ce lieu'}).waitFor();
    if (await page.locator('.fact').count() < 1) throw Error('Empty historic record ' + item.label);
    passed.push('Recognition and record ' + item.label);
    if (item.label === 'bou-inania') {
      await page.getByRole('button', {name:'Zellige', exact:true}).click();
      await page.getByRole('heading', {name:'Zellige', exact:true}).waitFor();
      passed.push('Documented craft links from Bou Inania to Zellige');
    }
    if (item.label === 'bab-mansour') {
      await page.getByRole('button', {name:'Partir de ce lieu'}).click();
      if (await page.locator('[name=departure]').inputValue() !== item.label) throw Error('Departure lost');
      await page.locator('[name=day]').fill('2026-12-23');
      await page.locator('[name=hours]').selectOption('2');
      await page.locator('[name=interests]').first().check();
      const reply = page.waitForResponse(res => res.url().endsWith('/itineraries'));
      await page.getByRole('button', {name:'Calculer la promenade'}).click();
      const trip = await (await reply).json();
      if (trip.status !== 'ok' || trip.minutes > 120) throw Error(JSON.stringify(trip));
      await page.getByRole('heading', {name:/min estimées/}).waitFor();
      await page.locator('.leaflet-container').waitFor();
      passed.push('Two-hour itinerary and map (' + trip.minutes + ' min)');
    }
  }
  await tab('Identifier une photo');
  const bad = await send({name:'photo.jpg',mimeType:'image/jpeg',buffer:Buffer.from('invalid JPEG')});
  if (bad.status() !== 422) throw Error('Invalid image was accepted');
  await page.getByRole('alert').filter({hasText:/Impossible de lire/}).waitFor();
  passed.push('Invalid photo (422)' );
  return passed;
}
