/* Tests for scientists.html (Scientists Read Drosie).
 *   node tests/site/scientists.test.js            (SITE_ROOT / BROWSER as in tests/site/lib.js)
 * Part 1 uses the real data/scientists.json (expects the empty state). Part 2 swaps in a FICTIONAL fixture to exercise
 * filters, players, validation and escaping. The fixture is never shipped on the site.
 */
const fs = require('fs'), path = require('path');
const L = require('./lib');
const fixture = fs.readFileSync(path.join(__dirname, 'fixtures/scientists-fixture.json'), 'utf8');

(async () => {
  const { srv, base } = await L.serve();
  const { browser, error, name } = await L.launch();
  console.log(`Browser: ${name}${error ? ' NOT AVAILABLE: ' + error : ''}`);
  if (error) { L.suite('scientists'); L.skip(`${name} NOT RUN (browser not installed)`); L.summary(); srv.close(); return; }
  const vis = (p, s) => p.locator(s).first().isVisible();

  /* ---------------- real data: empty state ---------------- */
  L.suite('scientists page: shipped data (no profiles yet)');
  let t = await L.open(browser, base, 'scientists.html', { wait: 900 }); let p = t.page;
  const real = JSON.parse(fs.readFileSync(path.join(L.ROOT, 'data/scientists.json'), 'utf8'));
  L.ok(Array.isArray(real.scientists) && real.scientists.length === 0, 'data/scientists.json ships with an empty scientists list (no invented profiles)');
  L.ok(await vis(p, '#srd-empty'), 'empty state is shown');
  L.ok(!(await vis(p, '#srd-grid')), 'no cards are shown');
  L.ok(/waiting for its first video/i.test(await p.locator('#srd-empty').innerText()) && /No scientist has been featured yet/i.test(await p.locator('#srd-empty').innerText()), 'empty state does not imply anyone has agreed to take part');
  L.ok((await p.locator('#f-topic option').count()) >= 5 && (await p.locator('#f-category option').count()) === 4 && (await p.locator('#f-language option').count()) >= 2, 'filters are populated from the vocabulary in the data file');
  L.ok(await vis(p, '#creator-video.srd-placeholder') && /temporary placeholder/i.test(await p.locator('#creator-video').innerText()), 'creator video shows a clearly labelled temporary placeholder');
  L.ok((await p.locator('video[autoplay], iframe').count()) === 0, 'no video element autoplays and no external player is loaded');
  const href = await p.locator('#srd-mail').getAttribute('href');
  const u = new URL(href);
  L.ok(u.protocol === 'mailto:' && decodeURIComponent(u.pathname) === 'drosiesworld@gmail.com', 'email button goes to drosiesworld@gmail.com', href);
  L.ok(u.searchParams.get('subject') === 'Scientists Read Drosie \u2013 Guest Scientist Participation', 'email subject is exactly "Scientists Read Drosie \u2013 Guest Scientist Participation"', u.searchParams.get('subject'));
  L.ok(/permission to share/i.test(u.searchParams.get('body') || ''), 'prefilled body asks the sender to confirm permission');
  L.ok((await p.locator('a[href$="storybook.html"]').count()) >= 2, 'links to the storybook are present');
  await p.click('#copy-email'); await p.waitForTimeout(300);
  L.ok(/drosiesworld@gmail\.com/.test(await p.locator('#copy-msg').innerText()), 'copy-email button reports the address');
  await p.selectOption('#f-category', 'Ask a Scientist'); await p.waitForTimeout(200);
  L.ok(/No videos yet for this selection/.test(await p.locator('#srd-status').innerText()) && await vis(p, '#srd-clear'), 'selecting a filter works on the empty gallery and offers "Clear filters"');
  await p.click('#srd-clear'); L.ok((await p.locator('#f-category').inputValue()) === '' && !(await vis(p, '#srd-clear')), 'Clear filters resets the selection');
  for (const a of ['#guest-scientist', '#scientists', '#ways', '#creator', '#permissions']) L.ok(await p.locator(a).count() === 1, `anchor target ${a} exists`);
  const nav = await p.locator('#navLinks a[href$="scientists.html"]').first().getAttribute('aria-current');
  L.ok(nav === 'page', 'Scientists link is in the main navigation and marked current');
  L.ok(t.errors.length === 0 && t.failed.length === 0, 'no JavaScript errors or failed local requests', t.errors.concat(t.failed).join(' | '));
  await t.context.close();

  /* ---------------- fixture data ---------------- */
  L.suite('scientists page: fictional fixture data (filters, players, validation)');
  async function openFixture(q, ctx) {
    const context = await browser.newContext(ctx || { viewport: { width: 1280, height: 900 } });
    const errors = []; await context.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort());
    await context.route('**/data/scientists.json', r => r.fulfill({ status: 200, contentType: 'application/json', body: fixture }));
    await context.route('**/videos/fixture-b-transcript.txt', r => r.fulfill({ status: 200, contentType: 'text/plain', body: 'Loaded transcript one.\n\nLoaded transcript two.' }));
    const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
    await page.goto(base + '/scientists.html' + (q || '')); await page.waitForTimeout(700);
    return { context, page, errors };
  }
  let f = await openFixture(); p = f.page;
  const names = () => p.locator('.srd-card h3').allInnerTexts();
  L.ok((await p.locator('.srd-card').count()) === 3, 'three valid entries shown; the one without permission and the one with an unsafe video are hidden');
  L.ok(!(await names()).join('|').includes('Hidden D') && !(await names()).join('|').includes('Broken E'), 'entry without permissionConfirmed and entry with a non-allowed video host are not published');
  L.ok(await p.evaluate(() => window.__xss === undefined), 'HTML in a name is shown as text and not executed');
  L.ok((await names())[0].includes('<img'), 'markup in data is displayed literally');
  L.ok(!(await p.locator('.srd-card a[href^="javascript"]').count()), 'unsafe profile link is not rendered');
  L.ok((await p.locator('.srd-card a[href="https://example.org/profile"][rel*="noopener"][target="_blank"]').count()) === 1, 'safe https profile link opens in a new tab with noopener');
  L.ok((await p.locator('.srd-photo--initials').count()) === 3 && (await p.locator('img.srd-photo').count()) === 0, 'photos are not shown without photoPermission (initials avatar used)');
  L.ok((await p.locator('video').count()) === 2 && (await p.locator('video[autoplay]').count()) === 0 && (await p.locator('video').first().getAttribute('preload')) === 'none', 'local video (and creator video) use controls, preload none, no autoplay');
  L.ok((await p.locator('.srd-card video track[kind="captions"]').count()) === 1 && (await p.locator('.srd-card .srd-badge--cc', { hasText: 'Captions' }).count()) === 1, 'local video has a captions track and a Captions badge');
  L.ok(!(await p.locator('#creator-video').evaluate(e => e.classList.contains('srd-placeholder'))) && (await p.locator('#creator-video video').count()) === 1, 'creator placeholder is replaced when a creator video is provided');
  L.ok((await p.locator('.srd-card iframe').count()) === 0, 'external players are not loaded before a click');
  // filters
  await p.selectOption('#f-topic', 'Genetics'); L.ok((await p.locator('.srd-card').count()) === 2 && /2 videos shown/.test(await p.locator('#srd-status').innerText()), 'topic filter: Genetics shows 2');
  await p.selectOption('#f-category', 'Meet a Scientist'); L.ok((await p.locator('.srd-card').count()) === 1, 'topic + category filters combine');
  await p.selectOption('#f-language', 'Spanish'); L.ok(await vis(p, '#srd-none') && (await p.locator('.srd-card').count()) === 0, 'no matches shows the "No videos match" state');
  await p.click('#srd-none-clear'); L.ok((await p.locator('.srd-card').count()) === 3, 'clear button restores all videos');
  await p.selectOption('#f-language', 'Spanish'); L.ok((await p.locator('.srd-card').count()) === 1 && (await names())[0].includes('Scientist B'), 'language filter works');
  L.ok(/category=|language=Spanish/.test(p.url()), 'filters are reflected in the address (shareable)', p.url());
  await p.selectOption('#f-language', ''); await p.selectOption('#f-topic', '');
  // players and transcripts
  const facade = p.locator('.srd-facade').first(); await facade.click(); await p.waitForTimeout(200);
  const src = await p.locator('.srd-card iframe').first().getAttribute('src');
  L.ok(/^https:\/\/www\.youtube-nocookie\.com\/embed\/aaaaaaaaaaa\?/.test(src) && !/autoplay/.test(src), 'YouTube loads in privacy-enhanced mode only after a click, without autoplay', src);
  await p.locator('.srd-facade').first().click(); await p.waitForTimeout(200);
  const src2 = await p.locator('.srd-card iframe').nth(1).getAttribute('src');
  L.ok(/^https:\/\/player\.vimeo\.com\/video\/123456789\?dnt=1$/.test(src2), 'Vimeo loads with Do-Not-Track and no autoplay', src2);
  await p.locator('.srd-card .srd-transcript summary').first().click(); L.ok(/First paragraph\./.test(await p.locator('.srd-card .srd-transcript-body').first().innerText()) && (await p.locator('.srd-card .srd-transcript-body').first().locator('p').count()) === 2, 'inline transcript opens and is split into paragraphs');
  await p.locator('.srd-card .srd-transcript summary').nth(1).click(); await p.waitForTimeout(400);
  L.ok(/Loaded transcript two/.test(await p.locator('.srd-card .srd-transcript-body').nth(1).innerText()), 'transcript file loads when opened');
  // keyboard
  await p.focus('#f-topic'); await p.keyboard.press('ArrowDown'); await p.waitForTimeout(150);
  L.ok((await p.locator('.srd-card').count()) <= 3 && (await p.locator('#f-topic').inputValue()) !== '', 'filters work from the keyboard');
  L.ok(f.errors.length === 0, 'no JavaScript errors', f.errors.join(' | '));
  await f.context.close();
  // preselected filters from the address
  f = await openFixture('?category=Meet%20a%20Scientist'); p = f.page;
  L.ok((await p.locator('.srd-card').count()) === 1 && (await p.locator('#f-category').inputValue()) === 'Meet a Scientist', 'filters can be preselected from the address');
  await f.context.close();
  // data check mode
  f = await openFixture('?check=1'); p = f.page;
  const check = await p.locator('#srd-check').innerText();
  L.ok(/permissionConfirmed is not true/.test(check) && /video needs a local/.test(check) && /profileUrl must start with https/.test(check), '?check=1 lists data problems for the site owner', check.slice(0, 200));
  await f.context.close();
  // mobile
  f = await openFixture('', { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: name === 'chromium' }); p = f.page;
  const ov = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
  L.ok(ov.sw <= ov.cw + 1, `no horizontal scroll at 390px with cards (scrollWidth ${ov.sw})`);
  L.ok(await p.evaluate(() => [...document.querySelectorAll('.srd-filters select')].every(s => s.getBoundingClientRect().height >= 40)), 'filter controls are touch-sized');
  await f.context.close();

  const failures = L.summary(); await browser.close(); srv.close(); process.exit(failures ? 1 : 0);
})().catch(e => { console.error('CRASH', e); process.exit(2); });
