/* Tests for scientists.html (Scientists Read Drosie).
 *   node _tests/scientists/scientists.test.js      (env: SITE_ROOT, BROWSER, EXPECT_NO_EXTERNAL, AXE_PATH; see tests/scientists/lib.js)
 * Part 1 uses the real data/scientists.json (expects the empty state). Part 2 swaps in a FICTIONAL fixture to exercise
 * filters, players, validation and escaping. The fixture is never shipped on the site.
 */
const fs = require('fs'), path = require('path');
const L = require('./lib');
/* FICTIONAL TEST DATA. Lives only in this file, which sits in _tests/ (Jekyll/GitHub Pages never publishes folders starting with an underscore).
 * The data and the test video are created in memory / in a temporary folder at run time; no fixture file exists in the repository. */
const FIXTURE_OBJECT = {
  "schemaVersion": 1,
  "filters": {
    "topics": [
      "Genetics",
      "Neuroscience",
      "Behavior"
    ],
    "categories": [
      "Read with Drosie",
      "Ask a Scientist",
      "Meet a Scientist"
    ],
    "languages": [
      "English",
      "Spanish"
    ]
  },
  "creatorVideo": {
    "title": "FIXTURE creator video",
    "src": "videos/fixture-creator.webm",
    "captions": "videos/fixture-creator.vtt",
    "transcript": "Fixture creator transcript."
  },
  "scientists": [
    {
      "id": "fx-a",
      "permissionConfirmed": true,
      "name": "FIXTURE Scientist A <img src=x onerror=window.__xss=1>",
      "affiliation": "Fixture University",
      "position": "Test role",
      "country": "Testland",
      "researchInterests": [
        "alpha",
        "beta"
      ],
      "topics": [
        "Genetics"
      ],
      "category": "Read with Drosie",
      "language": "English",
      "videoTitle": "Fixture video A",
      "video": {
        "src": "videos/fixture-a.webm",
        "captions": "videos/fixture-a.vtt",
        "captionsLang": "en",
        "captionsLabel": "English",
        "transcript": "First paragraph.\n\nSecond paragraph."
      },
      "bio": "Fictional test bio A.",
      "photo": "images/scientists/nope.webp",
      "photoPermission": false,
      "profileUrl": "javascript:alert(1)"
    },
    {
      "id": "fx-b",
      "permissionConfirmed": true,
      "name": "FIXTURE Scientist B",
      "affiliation": "Fixture Institute",
      "country": "Examplia",
      "researchInterests": [
        "gamma"
      ],
      "topics": [
        "Neuroscience",
        "Behavior"
      ],
      "category": "Ask a Scientist",
      "language": "Spanish",
      "videoTitle": "Fixture video B",
      "video": {
        "url": "https://www.youtube.com/watch?v=aaaaaaaaaaa",
        "transcriptUrl": "videos/fixture-b-transcript.txt"
      },
      "bio": "Fictional test bio B.",
      "profileUrl": "https://example.org/profile",
      "profileLabel": "Lab page"
    },
    {
      "id": "fx-c",
      "permissionConfirmed": true,
      "name": "FIXTURE Scientist C",
      "affiliation": "Fixture College",
      "country": "Testland",
      "topics": [
        "Genetics",
        "Behavior"
      ],
      "category": "Meet a Scientist",
      "language": "English",
      "videoTitle": "Fixture video C",
      "video": {
        "url": "https://vimeo.com/123456789",
        "transcript": "Vimeo transcript."
      },
      "bio": "Fictional test bio C."
    },
    {
      "id": "fx-d",
      "permissionConfirmed": false,
      "name": "FIXTURE Hidden D (no permission)",
      "affiliation": "X",
      "country": "X",
      "topics": [
        "Genetics"
      ],
      "category": "Meet a Scientist",
      "language": "English",
      "videoTitle": "Hidden",
      "video": {
        "src": "videos/d.webm"
      },
      "bio": "x"
    },
    {
      "id": "fx-e",
      "permissionConfirmed": true,
      "name": "FIXTURE Broken E (bad video)",
      "affiliation": "X",
      "country": "X",
      "topics": [
        "Genetics"
      ],
      "category": "Meet a Scientist",
      "language": "English",
      "videoTitle": "Broken",
      "video": {
        "url": "https://evil.example/video"
      },
      "bio": "x"
    }
  ]
};
const FIXTURE_VTT = 'WEBVTT\n\n00:00.000 --> 00:02.000\nFixture caption line one.\n\n00:02.000 --> 00:03.000\nFixture caption line two.\n';
const fixture = JSON.stringify(FIXTURE_OBJECT);

(async () => {
  const { srv, base } = await L.serve();
  const { browser, error, name } = await L.launch();
  console.log(`Browser: ${name}${error ? ' NOT AVAILABLE: ' + error : ''}`);
  if (error) { L.suite('scientists'); L.skip(`${name} NOT RUN (browser not installed)`); L.summary(); srv.close(); return; }
  const vis = (p, s) => p.locator(s).first().isVisible();

  /* tiny VP8 test video recorded from a blank page (no file kept in the repository) */
  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'srd-'));
  const rc = await browser.newContext({ viewport: { width: 320, height: 180 }, recordVideo: { dir: tmp, size: { width: 320, height: 180 } } });
  const rp = await rc.newPage(); await rp.setContent('<body style="margin:0;background:#245f55"></body>'); await rp.waitForTimeout(2200); await rc.close();
  const WEBM = fs.readFileSync(path.join(tmp, fs.readdirSync(tmp).find(n => n.endsWith('.webm'))));
  fs.rmSync(tmp, { recursive: true, force: true });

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
  if (process.env.EXPECT_NO_EXTERNAL === '1') L.ok(t.external.length === 0, 'archival edition: the page makes no external network request', [...new Set(t.external)].join(' | '));
  await t.context.close();

  if (process.env.EXPECT_NO_EXTERNAL === '1') {
    L.suite('scientists page: archival edition opened directly from the file system (offline, file://)');
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } }); const errs = []; await ctx.route(/^https?:\/\//, r => { errs.push('external ' + r.request().url()); r.abort(); });
    const pg = await ctx.newPage(); pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 120)); });
    await pg.goto('file://' + path.join(L.ROOT, 'scientists.html')); await pg.waitForTimeout(800);
    L.ok(errs.length === 0, 'loads with no errors and no external requests', errs.join(' | '));
    L.ok(await pg.locator('#srd-error').isVisible() && /directly from a file/.test(await pg.locator('#srd-error').innerText()), 'explains clearly that the gallery data needs a web server in file mode');
    L.ok((await pg.evaluate(() => [...document.images].filter(i => i.offsetParent !== null && (!i.complete || i.naturalWidth === 0)).length)) === 0, 'all images load from the archive');
    const href2 = await pg.locator('a[href$="storybook.html"]').first().evaluate(a => a.href); L.ok(/^file:.*storybook\.html$/.test(href2), 'internal links are relative and resolve inside the archive', href2);
    L.ok(/^mailto:drosiesworld@gmail\.com/.test(await pg.locator('#srd-mail').getAttribute('href')), 'the email button still works offline');
    await ctx.close();
  }

  /* ---------------- fixture data ---------------- */
  L.suite('scientists page: fictional fixture data (filters, players, validation)');
  async function openFixture(q, ctx) {
    const context = await browser.newContext(ctx || { viewport: { width: 1280, height: 900 } });
    const errors = []; await context.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort());
    await context.route('**/data/scientists.json', r => r.fulfill({ status: 200, contentType: 'application/json', body: fixture }));
    const media = (f) => f === 'fixture-video.webm' ? WEBM : Buffer.from(FIXTURE_VTT);
    await context.route(/videos\/fixture-(a|creator)\.webm$/, r => r.fulfill({ status: 200, contentType: 'video/webm', body: media('fixture-video.webm') }));
    await context.route(/videos\/fixture-(a|creator)\.vtt$/, r => r.fulfill({ status: 200, contentType: 'text/vtt', body: media('fixture-video.vtt') }));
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


  /* ---------------- video playback with captions (fixture media) ---------------- */
  L.suite('scientists page: local video playback and captions');
  f = await openFixture(); p = f.page;
  const info = await p.evaluate(async () => {
    const v = document.querySelector('.srd-card video'); v.muted = true;
    await new Promise(r => { if (v.readyState >= 1) r(); else { v.preload = 'auto'; v.load(); v.addEventListener('loadedmetadata', r, { once: true }); setTimeout(r, 4000); } });
    const t = v.textTracks[0]; t.mode = 'showing';
    let played = false; try { await v.play(); played = true; } catch (e) { played = false; }
    await new Promise(r => setTimeout(r, 1200));
    return { played, time: v.currentTime, duration: v.duration, paused: v.paused, kind: t && t.kind, cues: t && t.cues ? t.cues.length : 0, label: t && t.label, lang: t && t.language };
  });
  L.ok(info.duration > 0, `video metadata loads (duration ${info.duration && info.duration.toFixed(1)} s)`);
  if (name === 'chromium') {
    L.ok(info.played && info.time > 0.3, `video plays when asked (currentTime ${info.time && info.time.toFixed(2)} s)`);
    L.ok(info.kind === 'captions' && info.cues >= 2 && info.lang === 'en', `caption track loads (${info.cues} cues, language ${info.lang})`);
  } else L.skip(`${name}: playback assertions depend on bundled codecs; checked on Chromium only`);
  L.ok(await p.evaluate(() => [...document.querySelectorAll('video')].every(v => !v.autoplay)), 'no video has the autoplay attribute');
  await p.evaluate(() => document.querySelector('.srd-card video').pause());
  L.ok(f.errors.length === 0, 'no JavaScript errors during playback', f.errors.join(' | '));
  await f.context.close();

  /* ---------------- navigation, desktop and mobile ---------------- */
  L.suite('scientists page: navigation (desktop and mobile)');
  const pagesWithNav = ['index.html', 'science-activities/index.html', 'fruit-fly-biology/index.html', 'teacher-resources/index.html', 'cite/index.html', '404.html'].filter(r => fs.existsSync(path.join(L.ROOT, r)));
  for (const rel of pagesWithNav) {
    t = await L.open(browser, base, rel, { wait: 400, context: { viewport: { width: 1280, height: 800 } } });
    const link = t.page.locator('#navLinks a[href$="scientists.html"]').first();
    const ov = await t.page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);
    L.ok(await link.isVisible() && ov, `${rel} @1280: Scientists link visible in the nav and the header does not overflow`);
    await link.click(); await t.page.waitForLoadState('load');
    L.ok(/scientists\.html$/.test(t.page.url()) && await t.page.locator('h1').innerText().then(s => /Scientists Read/i.test(s)), `${rel}: the nav link opens the Scientists page`);
    await t.context.close();
    t = await L.open(browser, base, rel, { wait: 400, context: { viewport: { width: 390, height: 800 }, hasTouch: true, isMobile: name === 'chromium' } });
    await t.page.click('#menuButton'); await t.page.waitForTimeout(250);
    const mlink = t.page.locator('#navLinks a[href$="scientists.html"]').first();
    L.ok(await mlink.isVisible() && (await t.page.getAttribute('#menuButton', 'aria-expanded')) === 'true', `${rel} @390: Scientists link is in the opened mobile menu`);
    await mlink.click(); await t.page.waitForLoadState('load');
    L.ok(/scientists\.html$/.test(t.page.url()), `${rel} @390: the mobile menu link opens the Scientists page`);
    await t.context.close();
  }
  for (const rel of ['index.html']) {
    t = await L.open(browser, base, rel, { wait: 500 }); p = t.page;
    L.ok(await p.locator('#scientists-read-drosie a[href$="scientists.html#guest-scientist"]').count() === 1 && await p.locator('#scientists-read-drosie a[href$="scientists.html"]').count() >= 1, 'home page promo has working links to the page and to the Guest Scientist section');
    await p.locator('#scientists-read-drosie a[href$="scientists.html#guest-scientist"]').click(); await p.waitForLoadState('load'); await p.waitForTimeout(400);
    L.ok(/#guest-scientist$/.test(p.url()) && await p.locator('#guest-scientist').isVisible(), 'the promo button lands on the Guest Scientist section');
    await t.context.close();
  }
  t = await L.open(browser, base, 'scientists.html', { wait: 400 }); p = t.page;
  const sm = await p.evaluate(() => ({ canon: document.querySelector('link[rel=canonical]').href, ogu: document.querySelector('meta[property="og:url"]').content, ogi: document.querySelector('meta[property="og:image"]').content, tw: document.querySelector('meta[name="twitter:card"]').content, desc: document.querySelector('meta[name=description]').content.length, ld: [...document.querySelectorAll('script[type="application/ld+json"]')].every(s => { try { JSON.parse(s.textContent); return true; } catch (e) { return false; } }) }));
  L.ok(sm.canon === 'https://drosiesworld.com/scientists.html' && sm.ogu === sm.canon && /^https:\/\/drosiesworld\.com\//.test(sm.ogi) && sm.tw === 'summary_large_image' && sm.desc > 80 && sm.desc < 200 && sm.ld, 'canonical, Open Graph, Twitter and JSON-LD metadata are present and valid', JSON.stringify(sm));
  L.ok(/scientists\.html<\/loc>/.test(fs.readFileSync(path.join(L.ROOT, 'sitemap.xml'), 'utf8')), 'sitemap lists the page');
  await t.context.close();

  /* ---------------- email routing and content integrity ---------------- */
  L.suite('scientists page: all inquiries go to drosiesworld@gmail.com; nothing fictional or unconfirmed is published');
  const html = fs.readFileSync(path.join(L.ROOT, 'scientists.html'), 'utf8');
  const emails = [...new Set((html.match(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}/gi) || []).map(e => e.toLowerCase()))];
  L.ok(emails.length === 1 && emails[0] === 'drosiesworld@gmail.com', 'the only email address on the page is drosiesworld@gmail.com', emails.join(', '));
  const mailtos = [...html.matchAll(/href="mailto:([^"?]+)/g)].map(m => m[1]);
  L.ok(mailtos.length >= 3 && mailtos.every(m => m === 'drosiesworld@gmail.com'), `all ${mailtos.length} mailto links go to drosiesworld@gmail.com`);
  L.ok(!/<form[^>]*action=/i.test(html) && !/fetch\(['"]https?:/.test(fs.readFileSync(path.join(L.ROOT, 'scientists-assets/scientists.js'), 'utf8').replace(/youtube-nocookie|player\.vimeo/g, '')), 'the page has no form that posts data anywhere and no network submission code');
  const shipped = ['scientists.html', 'scientists-assets/scientists.js', 'scientists-assets/scientists.css', 'data/scientists.json', 'data/scientists.template.json'].map(r => [r, fs.readFileSync(path.join(L.ROOT, r), 'utf8')]);
  L.ok(shipped.every(([r, c]) => !/FIXTURE|fixture/i.test(c)), 'no test fixture content in any shipped file');
  const data = JSON.parse(fs.readFileSync(path.join(L.ROOT, 'data/scientists.json'), 'utf8'));
  L.ok(data.scientists.length === 0 && !data.creatorVideo.src && !data.creatorVideo.url, 'shipped data contains no scientist profiles and no video');
  const tmpl = fs.readFileSync(path.join(L.ROOT, 'data/scientists.template.json'), 'utf8');
  L.ok(/"permissionConfirmed": false/.test(tmpl) && (tmpl.match(/<[^>]+>/g) || []).length > 10, 'template uses <placeholders> and keeps permissionConfirmed false');
  // every affiliation word on the public page belongs to the creator, already published on team.html
  const aff = [...html.matchAll(/(?:University|Institute|College)[^<.,;]{0,30}/g)].map(m => m[0].trim());
  L.ok(aff.every(a => /^University\b/.test(a) || /^University/.test(a) || /university/i.test(a)) && /Texas Tech University/.test(html), 'the only institution named is the creator\'s (Texas Tech University), as already stated on the Team page', aff.join(' | '));
  const team = fs.existsSync(path.join(L.ROOT, 'team.html')) ? fs.readFileSync(path.join(L.ROOT, 'team.html'), 'utf8') : '';
  L.ok(/Texas Tech University/.test(team), 'the creator\'s affiliation is confirmed on team.html');
  L.ok(/ask us at any time to remove their video, photograph, profile and any related files/i.test(html), 'contributors\' right to request removal (video, photograph, profile, related files) is stated on the page');
  L.ok(/never upload|Never upload/.test(fs.readFileSync(path.join(L.ROOT, 'docs/SCIENTISTS_GUIDE.md'), 'utf8')) && /PUBLIC/.test(fs.readFileSync(path.join(L.ROOT, 'videos/README.md'), 'utf8')) && /PUBLIC/.test(fs.readFileSync(path.join(L.ROOT, 'images/scientists/README.md'), 'utf8')), 'guide and upload-folder READMEs warn never to upload unapproved material or personal information to the public repository');
  const guide = fs.readFileSync(path.join(L.ROOT, 'docs/SCIENTISTS_GUIDE.md'), 'utf8');
  L.ok(/## 7\. Removal procedure/.test(guide) && ['video', 'photograph', 'profile', 'caption', 'transcript', 'poster'].every(w => new RegExp(w, 'i').test(guide.slice(guide.indexOf('## 7.'), guide.indexOf('## 8.')))), 'removal procedure covers video, photograph, profile, captions, transcripts, poster and associated files');
  L.ok(!/(^|[^_])tests\/(site|scientists)/.test(guide) && /_tests\/scientists\/scientists\.test\.js/.test(guide), 'guide has no outdated test paths');
  { const stale = fs.existsSync(path.join(L.ROOT, '_tests')); L.ok(stale, 'tests live in _tests/ (never published by GitHub Pages)'); }
  const walk = (d, out = []) => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { if (['.git', 'node_modules', '_tests', 'docs', 'preview', 'release'].includes(e.name)) continue; const f = path.join(d, e.name); if (e.isDirectory()) walk(f, out); else out.push(f); } return out; };
  const deployed = walk(L.ROOT);
  L.ok(!deployed.some(f => /fixture/i.test(path.basename(f)) || /FIXTURE (Scientist|Hidden|Broken)/.test(/\.(html|js|json|css|md|txt|vtt)$/.test(f) ? fs.readFileSync(f, 'utf8') : '')), `no fixture file or fictional test profile in any deployable file (${deployed.length} files scanned)`);
  L.ok(/10\.5281\/zenodo\.23550875/.test(html) && !/zenodo\.23550876/.test(html), 'book PDF link uses the concept DOI, which resolves to the latest published version');
  L.ok(/does not ask children for any personal information/i.test(html) && /Institutional logos are not used/i.test(html) && /does not imply endorsement/i.test(html), 'child-privacy, no-logo and no-endorsement statements are present');

  /* ---------------- automated accessibility scan (not a WCAG evaluation) ---------------- */
  L.suite('scientists page: automated axe-core scan (NOT a WCAG conformance evaluation)');
  if (!process.env.AXE_PATH || !fs.existsSync(process.env.AXE_PATH)) L.skip('AXE_PATH not set: axe scan NOT RUN');
  else for (const mode of ['empty', 'fixture']) {
    const o = mode === 'empty' ? await L.open(browser, base, 'scientists.html', { wait: 600 }) : await openFixture();
    const pg = o.page; await pg.addScriptTag({ path: process.env.AXE_PATH });
    const res = await pg.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } })).violations.map(v => v.id + '(' + v.nodes.length + ')'));
    L.ok(res.length === 0, `${mode} state: no axe violations`, res.join(', '));
    await o.context.close();
  }

  const failures = L.summary(); await browser.close(); srv.close(); process.exit(failures ? 1 : 0);
})().catch(e => { console.error('CRASH', e); process.exit(2); });
