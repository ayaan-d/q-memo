(function () {
  'use strict';

  // ===== State =====
  let words = [];
  let currentIndex = -1;
  // 'arabic' | 'english' | null — which side is being quizzed (blurred)
  let quizMode = null;
  // false = blurred, true = revealed
  let revealed = false;
  // IndoPak spelling of each word, in the same order as words. On unless the reader chose Uthmani.
  let indopak = null;
  let useIndopak = false;
  // Which cards come up. groups[i] is the written form of word i; decks holds the word numbers of each form still in play.
  let byFrequency = localStorage.getItem('q-memo-frequency') !== '0';
  // 'top' | 'skip' | 'only' | null: one choice of words at a time
  let choice = localStorage.getItem('q-memo-choice') || (localStorage.getItem('q-memo-skip-common') === '1' ? 'skip' : null);
  let groups = null;
  let inChoice = null;   // choice -> whether word i belongs to it
  let pool = null;      // every word in play
  let decks = null;     // the same words, one list per written form
  // The 99 names of Allah are a list of their own (data/names.json); turning them on turns the choices above off
  let namesOn = localStorage.getItem('q-memo-names') === '1';
  let names = null;
  if (namesOn) choice = null;
  // By frequency is always off for the top 500 and the names; the reader's own setting returns afterwards
  const noFrequency = () => namesOn || choice === 'top';
  const cards = () => (namesOn && names ? names : words);

  // ===== DOM =====
  const $arabic = document.getElementById('arabic');
  const $translit = document.getElementById('transliteration');
  const $english = document.getElementById('english');
  const $ref = document.getElementById('reference');
  const $card = document.getElementById('card');
  const $cardArea = document.getElementById('card-area');
  const $loading = document.getElementById('loading');
  const $btnAr = document.getElementById('btn-toggle-arabic');
  const $btnEn = document.getElementById('btn-toggle-english');
  const $btnIndopak = document.getElementById('btn-indopak');
  const $btnFrequency = document.getElementById('btn-frequency');
  const $choices = Object.fromEntries(['top', 'skip', 'only'].map((c) => [c, document.getElementById('btn-' + c)]));
  const $btnNames = document.getElementById('btn-names');
  const $btnTheme = document.getElementById('btn-theme');
  const $hint = document.getElementById('hint');

  // ===== Load Data =====
  async function loadWords() {
    $loading.classList.add('visible');
    try {
      const resp = await fetch('data/words.json?v=3');
      words = await resp.json();
      await updateDeck();
      if (namesOn) await loadNames();
      await scriptReady;   // so the first card doesn't change script after it appears
      $loading.classList.remove('visible');
      showNext();
    } catch (err) {
      $loading.textContent = 'Error loading words.';
      console.error(err);
    }
  }

  // ===== Random Word =====
  const pick = (list) => list[Math.floor(Math.random() * list.length)];

  function getRandomIndex() {
    let idx;
    do {
      // By frequency: any word of the Quran, so repeated words come up more. Otherwise: any written form, then one of its places.
      if (cards() === names) idx = Math.floor(Math.random() * names.length);
      else if (!pool) idx = Math.floor(Math.random() * words.length);
      else idx = byFrequency && !noFrequency() ? pick(pool) : pick(pick(decks));
    } while (idx === currentIndex);
    return idx;
  }

  // Without either choice every word is in play, and data/groups.json isn't needed.
  async function updateDeck() {
    if (byFrequency && !choice) {
      pool = decks = null;
    } else {
      try {
        if (!groups) {
          const resp = await fetch('data/groups.json?v=4');
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          const data = await resp.json();
          groups = data.g;
          const common = new Set(data.common), top = new Set(data.top);
          inChoice = {
            top: (i) => top.has(groups[i]),
            skip: (i) => !common.has(groups[i]),
            only: (i) => common.has(groups[i]),
          };
        }
        const byForm = new Map();
        pool = [];
        groups.forEach((g, i) => {
          if (choice && !inChoice[choice](i)) return;
          pool.push(i);
          if (byForm.has(g)) byForm.get(g).push(i); else byForm.set(g, [i]);
        });
        decks = [...byForm.values()];
      } catch (err) {
        console.error(err);
        byFrequency = true;
        choice = null;
        pool = decks = null;
      }
    }
    showSwitches();
  }

  function showSwitches() {
    $btnNames.setAttribute('aria-checked', namesOn);
    $btnFrequency.setAttribute('aria-checked', byFrequency && !noFrequency());
    $btnFrequency.disabled = noFrequency();
    for (const [c, b] of Object.entries($choices)) b.setAttribute('aria-checked', c === choice);
  }

  async function toggleFrequency() {
    if (noFrequency()) return;
    byFrequency = !byFrequency;
    localStorage.setItem('q-memo-frequency', byFrequency ? '1' : '0');
    showSwitches();
    if (words.length) await updateDeck();
  }

  async function loadNames() {
    try {
      if (!names) {
        const resp = await fetch('data/names.json');
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        names = await resp.json();
      }
    } catch (err) {
      console.error(err);
      namesOn = false;
      showSwitches();
    }
  }

  function saveChoice() {
    localStorage.removeItem('q-memo-skip-common');
    localStorage.setItem('q-memo-names', namesOn ? '1' : '0');
    if (choice) localStorage.setItem('q-memo-choice', choice); else localStorage.removeItem('q-memo-choice');
  }

  async function toggleNames() {
    namesOn = !namesOn;
    if (namesOn) choice = null;
    saveChoice();
    showSwitches();
    if (namesOn) await loadNames();
    if (!words.length) return;
    await updateDeck();
    currentIndex = -1;
    showNext();
  }

  // turning one on turns the others off
  async function toggleChoice(c) {
    choice = choice === c ? null : c;
    const hadNames = namesOn;
    namesOn = false;
    saveChoice();
    showSwitches();
    if (hadNames) currentIndex = -1;
    if (!words.length) return;
    await updateDeck();
    if (hadNames) return showNext();
    // don't leave a word on screen that was just left out
    if (choice && currentIndex >= 0 && !inChoice[choice](currentIndex)) showNext();
  }

  function updateHint() {
    if (quizMode && !revealed) {
      $hint.textContent = 'tap to reveal';
    } else {
      $hint.textContent = 'tap for next word';
    }
  }

  function applyBlur() {
    // Clear all blurs
    $arabic.classList.remove('blurred');
    $translit.classList.remove('blurred');
    $english.classList.remove('blurred');

    if (!revealed) {
      if (quizMode === 'arabic') {
        // Blur arabic + transliteration together
        $arabic.classList.add('blurred');
        $translit.classList.add('blurred');
      } else if (quizMode === 'english') {
        $english.classList.add('blurred');
      }
    }
  }

  function showArabic() {
    const on = useIndopak && indopak !== null;
    $arabic.classList.toggle('indopak', on);
    if (currentIndex >= 0) $arabic.textContent = cards() === names ? names[currentIndex][on ? 'ip' : 'ar'] : on ? indopak[currentIndex] : words[currentIndex].ar;
  }

  function showWord() {
    const w = cards()[currentIndex];
    showArabic();
    $translit.textContent = w.tl || '';
    $english.textContent = w.en;
    $ref.textContent = w.s ? `${w.s}:${w.a}:${w.w}` : `${currentIndex + 1} of ${names.length}${w.ref ? ` · Quran ${w.ref}` : ''}`;

    revealed = false;
    applyBlur();
    updateHint();
  }

  function showNext() {
    if (!words.length) return;

    // Quick fade out
    $card.classList.remove('fade-in');
    $card.classList.add('fade-out');

    setTimeout(() => {
      currentIndex = getRandomIndex();
      showWord();

      $card.classList.remove('fade-out');
      $card.classList.add('fade-in');
    }, 150);
  }

  function handleTap() {
    if (quizMode && !revealed) {
      // First tap: reveal the blurred text
      revealed = true;
      applyBlur();
      updateHint();
    } else {
      // Second tap (or no quiz mode): next word
      showNext();
    }
  }

  // ===== Quiz Mode Toggles =====
  function setQuizMode(mode) {
    if (quizMode === mode) {
      // Tapping same button turns quiz mode OFF — show everything
      quizMode = null;
    } else {
      quizMode = mode;
    }
    revealed = false;

    // Update button states
    $btnAr.classList.toggle('active', quizMode === 'arabic');
    $btnEn.classList.toggle('active', quizMode === 'english');

    // Neither active = neutral look
    if (!quizMode) {
      $btnAr.classList.add('neutral');
      $btnEn.classList.add('neutral');
    } else {
      $btnAr.classList.remove('neutral');
      $btnEn.classList.remove('neutral');
    }

    // Apply immediately — no delay
    applyBlur();
    updateHint();
  }

  // ===== IndoPak Script =====
  // The font and the text go together: the IndoPak font needs its own spelling.
  function switchScript() {
    localStorage.setItem('q-memo-script', useIndopak ? 'uthmani' : 'indopak');
    setIndopak(!useIndopak);
  }

  async function setIndopak(on) {
    useIndopak = on;
    // the button names the script on screen
    $btnIndopak.textContent = on ? 'IndoPak' : 'Uthmani';
    $btnIndopak.title = $btnIndopak.ariaLabel = on ? 'IndoPak script. Switch to Uthmani' : 'Uthmani script. Switch to IndoPak';
    if (on && !indopak) {
      try {
        const [resp] = await Promise.all([fetch('data/indopak.json'), document.fonts.load('46px IndoPak', 'ب')]);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        indopak = await resp.json();
      } catch (err) {
        console.error(err);
        if (useIndopak) setIndopak(false);
        return;
      }
    }
    showArabic();
  }

  function toggleTheme() {
    const html = document.documentElement;
    const current = html.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('q-memo-theme', next);
  }

  // ===== Event Listeners =====
  $cardArea.addEventListener('click', handleTap);


  $btnAr.addEventListener('click', (e) => { e.stopPropagation(); setQuizMode('arabic'); });
  $btnEn.addEventListener('click', (e) => { e.stopPropagation(); setQuizMode('english'); });
  $btnIndopak.addEventListener('click', (e) => { e.stopPropagation(); switchScript(); });
  $btnTheme.addEventListener('click', (e) => { e.stopPropagation(); toggleTheme(); });

  const $stats = document.getElementById('stats');
  document.getElementById('btn-stats').addEventListener('click', () => $stats.showModal());
  document.getElementById('btn-stats-close').addEventListener('click', () => $stats.close());
  $stats.addEventListener('click', (e) => { if (e.target === $stats) $stats.close(); });   // a tap outside it

  $btnFrequency.addEventListener('click', toggleFrequency);
  for (const [c, b] of Object.entries($choices)) b.addEventListener('click', () => toggleChoice(c));
  $btnNames.addEventListener('click', toggleNames);

  // The info circles open on hover (style.css); on a touch screen, a tap opens and closes them
  document.addEventListener('click', (e) => {
    const option = e.target.closest('.info')?.parentElement;
    for (const o of document.querySelectorAll('.option')) o.classList.toggle('open', o === option && !o.classList.contains('open'));
  });

  // Keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || $stats.open) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || e.key === ' ') {
      e.preventDefault();
      handleTap();
    } else if (e.key === 'a' || e.key === 'A') {
      setQuizMode('arabic');
    } else if (e.key === 'e' || e.key === 'E') {
      setQuizMode('english');
    } else if (e.key === '?') {
      $stats.showModal();
    } else if (e.key === 'i' || e.key === 'I') {
      switchScript();
    } else if (e.key === 'n' || e.key === 'N') {
      toggleNames();
    } else if (e.key === 'f' || e.key === 'F') {
      toggleFrequency();
    } else if ('tco'.includes(e.key.toLowerCase())) {
      toggleChoice({ t: 'top', c: 'skip', o: 'only' }[e.key.toLowerCase()]);
    } else if (e.key === 'Escape') {
      document.querySelectorAll('.option.open').forEach((o) => o.classList.remove('open'));
    } else if (e.key === 'd' || e.key === 'D') {
      toggleTheme();
    }
  });

  // ===== Init =====
  const savedTheme = localStorage.getItem('q-memo-theme');
  if (savedTheme) {
    document.documentElement.setAttribute('data-theme', savedTheme);
  }

  // Start with both buttons in neutral state (nothing blurred)
  $btnAr.classList.remove('active');
  $btnEn.classList.remove('active');
  $btnAr.classList.add('neutral');
  $btnEn.classList.add('neutral');

  showSwitches();
  const scriptReady = setIndopak(localStorage.getItem('q-memo-script') !== 'uthmani');

  loadWords();
})();
