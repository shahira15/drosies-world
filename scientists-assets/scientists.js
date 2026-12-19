/* Scientists Read Drosie: gallery, filters and creator video.
 * Data: data/scientists.json (edit that file; see docs/SCIENTISTS_GUIDE.md).
 * Safety: all text is inserted with textContent (never innerHTML); only local files and YouTube/Vimeo links are accepted;
 * nothing autoplays; external players load only after a click; entries without permissionConfirmed === true are never shown.
 * Add ?check=1 to the page address to list problems found in the data file.
 */
(function () {
  'use strict';
  var DATA_URL = 'data/scientists.json';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var params = new URLSearchParams(location.search);
  var checkMode = params.get('check') === '1';
  var problems = [];
  var state = { all: [], vocab: { topics: [], categories: [], languages: [] }, shown: 0 };

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'class') n.className = v; else if (k === 'text') n.textContent = v; else n.setAttribute(k, v === true ? '' : v);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  var str = function (v) { return typeof v === 'string' ? v.trim() : ''; };
  var list = function (v) { return Array.isArray(v) ? v.map(str).filter(Boolean) : []; };

  /* ---------- link and media validation ---------- */
  function safeLocal(p) {                       // relative or single-slash path to a file we host
    p = str(p);
    if (!p || /^[a-z][a-z0-9+.-]*:/i.test(p) || p.indexOf('//') === 0 || p.indexOf('..') !== -1 || /[\s<>"']/.test(p)) return '';
    return p;
  }
  function safeHttps(u) {
    u = str(u);
    try { var x = new URL(u); return x.protocol === 'https:' ? x.href : ''; } catch (e) { return ''; }
  }
  function parseVideo(v) {
    v = v || {};
    var local = safeLocal(v.src);
    if (local && /\.(mp4|webm|ogv|m4v)$/i.test(local)) return { kind: 'local', src: local };
    var u = safeHttps(v.url), m;
    if (u) {
      var x = new URL(u), h = x.hostname.replace(/^www\./, '');
      if (h === 'youtu.be') { m = x.pathname.match(/^\/([\w-]{11})/); if (m) return { kind: 'youtube', id: m[1] }; }
      if (h === 'youtube.com' || h === 'm.youtube.com' || h === 'youtube-nocookie.com') {
        m = x.pathname.match(/^\/(?:embed|shorts)\/([\w-]{11})/) || (x.searchParams.get('v') || '').match(/^([\w-]{11})$/);
        if (m) return { kind: 'youtube', id: m[1] };
      }
      if (h === 'vimeo.com' || h === 'player.vimeo.com') { m = x.pathname.match(/(?:video\/)?(\d{6,})/); if (m) return { kind: 'vimeo', id: m[1] }; }
    }
    return null;
  }

  /* ---------- validation (an entry that fails is not shown) ---------- */
  function validate(raw, i, vocab) {
    var label = 'Entry ' + (i + 1) + (raw && raw.name ? ' (' + str(raw.name) + ')' : '');
    var errs = [], warns = [];
    if (!raw || typeof raw !== 'object') { problems.push({ level: 'error', msg: label + ': not an object' }); return null; }
    if (raw.permissionConfirmed !== true) errs.push('permissionConfirmed is not true, so the entry is hidden (publish only with permission)');
    ['name', 'affiliation', 'country', 'category', 'language', 'videoTitle', 'bio'].forEach(function (k) { if (!str(raw[k])) errs.push('missing "' + k + '"'); });
    var vid = parseVideo(raw.video);
    if (!vid) errs.push('video needs a local "src" (.mp4/.webm) or a YouTube/Vimeo "url"');
    if (str(raw.category) && vocab.categories.indexOf(str(raw.category)) === -1) errs.push('category must be one of: ' + vocab.categories.join(', '));
    var topics = list(raw.topics);
    if (!topics.length) warns.push('no topics, so the entry cannot be found with the topic filter');
    topics.forEach(function (t) { if (vocab.topics.indexOf(t) === -1) warns.push('topic "' + t + '" is not in filters.topics (add it there)'); });
    if (str(raw.language) && vocab.languages.indexOf(str(raw.language)) === -1) warns.push('language "' + str(raw.language) + '" is not in filters.languages (add it there)');
    var v = raw.video || {};
    if (!str(v.captions) && !str(v.transcript) && !str(v.transcriptUrl)) warns.push('no captions or transcript: please provide at least one (accessibility)');
    if (str(v.captions) && !safeLocal(v.captions)) errs.push('captions must be a local .vtt file path');
    if (str(raw.photo) && raw.photoPermission !== true) warns.push('photo ignored: photoPermission is not true');
    if (str(raw.photo) && !safeLocal(raw.photo)) warns.push('photo path not accepted');
    if (str(raw.profileUrl) && !safeHttps(raw.profileUrl)) warns.push('profileUrl must start with https://');
    errs.forEach(function (m) { problems.push({ level: 'error', msg: label + ': ' + m }); });
    warns.forEach(function (m) { problems.push({ level: 'warning', msg: label + ': ' + m }); });
    if (errs.length) return null;
    return {
      id: str(raw.id) || 'scientist-' + (i + 1), name: str(raw.name), affiliation: str(raw.affiliation), position: str(raw.position),
      country: str(raw.country), interests: list(raw.researchInterests), topics: topics, category: str(raw.category), language: str(raw.language),
      title: str(raw.videoTitle), video: vid, vraw: v, bio: str(raw.bio),
      photo: raw.photoPermission === true ? safeLocal(raw.photo) : '', photoAlt: str(raw.photoAlt),
      profileUrl: safeHttps(raw.profileUrl), profileLabel: str(raw.profileLabel) || 'Professional profile'
    };
  }

  /* ---------- video players (nothing autoplays) ---------- */
  function transcriptBlock(v, idBase) {
    var text = str(v.transcript), url = safeLocal(v.transcriptUrl);
    if (!text && !url) return null;
    var body = el('div', { class: 'srd-transcript-body', id: idBase + '-tx' });
    var d = el('details', { class: 'srd-transcript' }, [el('summary', { text: 'Read the transcript' }), body]);
    function fill(t) { body.textContent = ''; t.split(/\n{2,}/).forEach(function (p) { if (p.trim()) body.appendChild(el('p', { text: p.trim() })); }); }
    if (text) fill(text);
    else d.addEventListener('toggle', function () {
      if (!d.open || body.dataset.loaded) return; body.dataset.loaded = '1'; body.textContent = 'Loading transcript...';
      fetch(url).then(function (r) { if (!r.ok) throw new Error(); return r.text(); }).then(fill).catch(function () { body.textContent = 'The transcript could not be loaded. Please try again later.'; });
    });
    return d;
  }
  function buildPlayer(vid, v, title, idBase) {
    var box = el('div', { class: 'srd-player' });
    if (vid.kind === 'local') {
      var video = el('video', { controls: true, preload: 'none', playsinline: true, 'aria-label': title });
      var poster = safeLocal(v.poster); if (poster) video.setAttribute('poster', poster);
      video.appendChild(el('source', { src: vid.src }));
      var cap = safeLocal(v.captions);
      if (cap) video.appendChild(el('track', { kind: 'captions', src: cap, srclang: str(v.captionsLang) || 'en', label: str(v.captionsLabel) || 'Captions' }));
      video.appendChild(document.createTextNode('Your browser cannot play this video. '));
      box.appendChild(video);
      return box;
    }
    var host = vid.kind === 'youtube' ? 'YouTube (privacy-enhanced mode)' : 'Vimeo';
    var btn = el('button', { type: 'button', class: 'srd-facade', 'aria-label': 'Load video player for: ' + title }, [
      el('span', { class: 'srd-facade-play', 'aria-hidden': 'true', text: '\u25B6' }),
      el('span', { class: 'srd-facade-text', text: 'Load video player' }),
      el('span', { class: 'srd-facade-note', text: 'Loads ' + host + '. Nothing plays until you press play.' })
    ]);
    var poster2 = safeLocal(v.poster); if (poster2) btn.style.backgroundImage = 'url("' + poster2 + '")';
    btn.addEventListener('click', function () {
      var src = vid.kind === 'youtube' ? 'https://www.youtube-nocookie.com/embed/' + vid.id + '?rel=0&modestbranding=1' : 'https://player.vimeo.com/video/' + vid.id + '?dnt=1';
      var f = el('iframe', { src: src, title: title, loading: 'lazy', referrerpolicy: 'strict-origin-when-cross-origin', allow: 'encrypted-media; picture-in-picture; fullscreen', allowfullscreen: true });
      box.replaceChild(f, btn); f.focus();
    });
    box.appendChild(btn);
    return box;
  }

  /* ---------- gallery ---------- */
  function initials(name) { return name.split(/\s+/).filter(function (w) { return /^[A-Za-z\u00C0-\u024F]/.test(w); }).slice(0, 2).map(function (w) { return w[0].toUpperCase(); }).join('') || '?'; }
  function card(s) {
    var base = 'srd-' + s.id.replace(/[^a-z0-9-]/gi, '-');
    var avatar = s.photo
      ? el('img', { class: 'srd-photo', src: s.photo, alt: s.photoAlt || ('Photo of ' + s.name), width: 96, height: 96, loading: 'lazy', decoding: 'async' })
      : el('span', { class: 'srd-photo srd-photo--initials', 'aria-hidden': 'true', text: initials(s.name) });
    var meta = [s.position, s.affiliation].filter(Boolean).join(', ');
    var head = el('header', { class: 'srd-card-head' }, [avatar, el('div', null, [
      el('h3', { id: base + '-h', text: s.name }),
      el('p', { class: 'srd-affil', text: meta }),
      el('p', { class: 'srd-country', text: s.country })
    ])]);
    var badges = el('p', { class: 'srd-badges' }, [
      el('span', { class: 'srd-badge srd-badge--cat', text: s.category }),
      el('span', { class: 'srd-badge', text: s.language }),
      (s.vraw.captions ? el('span', { class: 'srd-badge srd-badge--cc', text: 'Captions' }) : null),
      ((s.vraw.transcript || s.vraw.transcriptUrl) ? el('span', { class: 'srd-badge srd-badge--cc', text: 'Transcript' }) : null)
    ]);
    var a = el('article', { class: 'srd-card', 'aria-labelledby': base + '-h' }, [
      head, el('h4', { class: 'srd-vtitle', text: s.title }), badges, buildPlayer(s.video, s.vraw, s.title, base), transcriptBlock(s.vraw, base),
      el('p', { class: 'srd-bio', text: s.bio })
    ]);
    if (s.interests.length) a.appendChild(el('p', { class: 'srd-interests' }, [el('strong', { text: 'Research interests: ' }), s.interests.join(', ')]));
    if (s.profileUrl) a.appendChild(el('p', { class: 'srd-profile' }, [el('a', { href: s.profileUrl, rel: 'noopener noreferrer nofollow', target: '_blank' }, [s.profileLabel + ' (opens in a new tab)'])]));
    a.appendChild(el('p', { class: 'srd-disclaimer', text: 'Shared with the scientist\u2019s permission. Views are the individual\u2019s own and do not imply endorsement by any institution.' }));
    return a;
  }
  function fillSelect(sel, values) {
    values.forEach(function (v) { sel.appendChild(el('option', { value: v, text: v })); });
  }
  function currentFilters() { return { topic: $('#f-topic').value, category: $('#f-category').value, language: $('#f-language').value }; }
  function render() {
    var f = currentFilters();
    var grid = $('#srd-grid'), status = $('#srd-status'), empty = $('#srd-empty'), none = $('#srd-none');
    var items = state.all.filter(function (s) {
      return (!f.topic || s.topics.indexOf(f.topic) !== -1) && (!f.category || s.category === f.category) && (!f.language || s.language === f.language);
    });
    grid.textContent = '';
    items.forEach(function (s) { grid.appendChild(card(s)); });
    var active = !!(f.topic || f.category || f.language);
    empty.hidden = !(state.all.length === 0);
    none.hidden = !(state.all.length > 0 && items.length === 0);
    grid.hidden = items.length === 0;
    $('#srd-clear').hidden = !active;
    status.textContent = state.all.length === 0
      ? (active ? 'No videos yet for this selection. The gallery is waiting for its first videos.' : 'No videos yet. The gallery is waiting for its first videos.')
      : (items.length === 1 ? '1 video shown' : items.length + ' videos shown') + (active ? ' for the selected filters' : '');
    var q = new URLSearchParams(); if (f.topic) q.set('topic', f.topic); if (f.category) q.set('category', f.category); if (f.language) q.set('language', f.language); if (checkMode) q.set('check', '1');
    try { history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q.toString() : '') + location.hash); } catch (e) { /* ignore */ }
  }
  function showProblems() {
    var box = $('#srd-check'); if (!box || !checkMode) return;
    box.hidden = false; box.textContent = '';
    box.appendChild(el('h3', { text: 'Data check (visible only with ?check=1)' }));
    if (!problems.length) { box.appendChild(el('p', { text: 'No problems found in data/scientists.json. ' + state.all.length + ' entr' + (state.all.length === 1 ? 'y is' : 'ies are') + ' shown.' })); return; }
    var ul = el('ul'); problems.forEach(function (p) { ul.appendChild(el('li', { text: p.level.toUpperCase() + ': ' + p.msg })); }); box.appendChild(ul);
  }

  /* ---------- creator video ---------- */
  function initCreator(cv) {
    var slot = $('#creator-video'); if (!slot) return;
    cv = cv || {};
    var vid = parseVideo(cv);
    if (!vid) return;                                    // keep the labelled placeholder
    var title = str(cv.title) || 'Introduction from Shahira Helal Arzoo';
    slot.textContent = '';
    slot.classList.remove('srd-placeholder');
    slot.appendChild(buildPlayer(vid, cv, title, 'creator'));
    var tx = transcriptBlock(cv, 'creator'); if (tx) slot.appendChild(tx);
  }

  /* ---------- start ---------- */
  function start(data) {
    var vocab = data.filters || {};
    state.vocab = { topics: list(vocab.topics), categories: list(vocab.categories), languages: list(vocab.languages) };
    if (!state.vocab.categories.length) state.vocab.categories = ['Read with Drosie', 'Ask a Scientist', 'Meet a Scientist'];
    (Array.isArray(data.scientists) ? data.scientists : []).forEach(function (raw, i) { var s = validate(raw, i, state.vocab); if (s) state.all.push(s); });
    state.all.forEach(function (s) {                    // make sure every shown value can be filtered
      s.topics.forEach(function (t) { if (state.vocab.topics.indexOf(t) === -1) state.vocab.topics.push(t); });
      if (state.vocab.languages.indexOf(s.language) === -1) state.vocab.languages.push(s.language);
    });
    fillSelect($('#f-topic'), state.vocab.topics); fillSelect($('#f-category'), state.vocab.categories); fillSelect($('#f-language'), state.vocab.languages);
    ['topic', 'category', 'language'].forEach(function (k) { var v = params.get(k), s = $('#f-' + k); if (v && Array.prototype.some.call(s.options, function (o) { return o.value === v; })) s.value = v; });
    initCreator(data.creatorVideo);
    render(); showProblems();
  }
  function failed(why) {
    $('#srd-status').textContent = 'The video gallery could not be loaded.';
    $('#srd-loading').hidden = true; var e = $('#srd-error'); if (e) e.hidden = false;
    if (why === 'file') { var m = $('#srd-error p'); if (m) m.textContent = 'This page is open directly from a file, and browsers do not allow the gallery data to be read in that mode. Open it from the website, or serve this folder with any web server (for example "python3 -m http.server"), and the gallery will load.'; }
  }
  function wire() {
    ['f-topic', 'f-category', 'f-language'].forEach(function (id) { $('#' + id).addEventListener('change', render); });
    $('#srd-clear').addEventListener('click', function () { ['f-topic', 'f-category', 'f-language'].forEach(function (id) { $('#' + id).value = ''; }); render(); $('#f-topic').focus(); });
    $('#srd-none-clear').addEventListener('click', function () { $('#srd-clear').click(); });
    var copy = $('#copy-email');
    if (copy) copy.addEventListener('click', function () {
      var addr = copy.getAttribute('data-email'), msg = $('#copy-msg');
      function done(ok) { msg.textContent = ok ? 'Email address copied: ' + addr : 'Copy failed. The address is ' + addr; }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(addr).then(function () { done(true); }, function () { done(false); });
      else { var t = el('textarea', { readonly: true }); t.value = addr; t.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(t); t.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (e) { /* ignore */ } document.body.removeChild(t); done(ok); }
    });
  }
  document.addEventListener('DOMContentLoaded', function () {
    wire();
    if (location.protocol === 'file:') { failed('file'); return; }   // fetch is blocked on file://; explain instead of logging an error
    fetch(DATA_URL, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (d) { $('#srd-loading').hidden = true; start(d); }).catch(failed);
  });
})();
