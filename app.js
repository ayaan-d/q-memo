(function () {
  'use strict';

  // ===== State =====
  let words = [];
  let currentIndex = -1;
  // 'arabic' | 'english' | null — which side is being quizzed (blurred)
  let quizMode = null;
  // false = blurred, true = revealed
  let revealed = false;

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
  const $btnTheme = document.getElementById('btn-theme');
  const $hint = document.getElementById('hint');

  // ===== Load Data =====
  async function loadWords() {
    $loading.classList.add('visible');
    try {
      const resp = await fetch('data/words.json');
      words = await resp.json();
      $loading.classList.remove('visible');
      showNext();
    } catch (err) {
      $loading.textContent = 'Error loading words.';
      console.error(err);
    }
  }

  // ===== Random Word =====
  function getRandomIndex() {
    if (words.length <= 1) return 0;
    let idx;
    do {
      idx = Math.floor(Math.random() * words.length);
    } while (idx === currentIndex);
    return idx;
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

  function showWord() {
    const w = words[currentIndex];
    $arabic.textContent = w.ar;
    $translit.textContent = w.tl || '';
    $english.textContent = w.en;
    $ref.textContent = `${w.s}:${w.a}:${w.w}`;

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
  $btnTheme.addEventListener('click', (e) => { e.stopPropagation(); toggleTheme(); });

  // Keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || e.key === ' ') {
      e.preventDefault();
      handleTap();
    } else if (e.key === 'a' || e.key === 'A') {
      setQuizMode('arabic');
    } else if (e.key === 'e' || e.key === 'E') {
      setQuizMode('english');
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

  loadWords();
})();
