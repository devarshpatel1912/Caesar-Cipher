/**
 * Caesar Cipher Interactive Web Application
 * Handles Real-time Encryption/Decryption, Interactive Visualizations,
 * Theme Switching, Copy/Download, and Educational Brute-Force Explanations.
 */

document.addEventListener('DOMContentLoaded', () => {
  // --- DOM Elements ---
  const csrfTokenMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfTokenMeta ? csrfTokenMeta.getAttribute('content') : '';

  // Mode Tabs
  const modeEncryptTab = document.getElementById('mode-encrypt-tab');
  const modeDecryptTab = document.getElementById('mode-decrypt-tab');
  const currentModeInput = document.getElementById('current-mode-input');
  const actionButton = document.getElementById('main-action-button');
  const actionBtnText = document.getElementById('action-button-text');
  const actionBtnIcon = document.getElementById('action-button-icon');

  // Input & Shift Controls
  const messageInput = document.getElementById('message-input');
  const charCounter = document.getElementById('char-counter');
  const clearInputBtn = document.getElementById('clear-input-btn');
  const shiftSlider = document.getElementById('shift-slider');
  const shiftBadge = document.getElementById('shift-badge-val');
  const stepperMinusBtn = document.getElementById('stepper-minus');
  const stepperPlusBtn = document.getElementById('stepper-plus');
  const presetChips = document.querySelectorAll('.preset-chip');

  // Output Section
  const outputSection = document.getElementById('output-section');
  const outputDisplay = document.getElementById('output-display');
  const copyOutputBtn = document.getElementById('copy-output-btn');
  const downloadOutputBtn = document.getElementById('download-output-btn');
  const clearOutputBtn = document.getElementById('clear-output-btn');
  const swapOutputBtn = document.getElementById('swap-output-btn');
  const triggerBruteforceBtn = document.getElementById('trigger-bruteforce-btn');

  // Visualization & Demonstration Cards
  const alphabetOriginalRow = document.getElementById('alphabet-original-row');
  const alphabetShiftedRow = document.getElementById('alphabet-shifted-row');
  const alphabetExplanatoryText = document.getElementById('alphabet-explanatory-text');
  const howPlaintext = document.getElementById('how-plaintext');
  const howShift = document.getElementById('how-shift');
  const howCiphertext = document.getElementById('how-ciphertext');

  // Session History
  const sessionHistoryList = document.getElementById('session-history-list');
  const miniClearHistoryBtn = document.getElementById('mini-clear-history-btn');

  // Brute-force Modal
  const bruteforceModal = document.getElementById('bruteforce-modal');
  const closeBruteforceModalBtn = document.getElementById('close-bruteforce-modal');
  const bruteforceCiphertextDisplay = document.getElementById('bf-ciphertext-display');
  const bruteforceKnownInput = document.getElementById('bf-known-plaintext');
  const bruteforceVerifyBtn = document.getElementById('bf-verify-btn');
  const bruteforceResultsGrid = document.getElementById('bf-results-grid');

  // Theme & Mobile Navigation
  const themeToggleBtn = document.getElementById('theme-toggle-btn');
  const navMobileBtn = document.getElementById('nav-mobile-btn');
  const navLinksMenu = document.getElementById('nav-links-menu');

  // State
  let currentMode = 'encrypt'; // 'encrypt' or 'decrypt'
  let currentShift = 3;
  const UPPERCASE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

  // --- Theme Management ---
  const savedTheme = localStorage.getItem('caesar_theme') || 'dark';
  applyTheme(savedTheme);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      const activeTheme = document.documentElement.getAttribute('data-theme') || 'dark';
      const newTheme = activeTheme === 'dark' ? 'light' : 'dark';
      applyTheme(newTheme);
      localStorage.setItem('caesar_theme', newTheme);
      showToast(`Switched to ${newTheme} theme`, 'info');
    });
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
  }

  // --- Mobile Navigation Toggle ---
  if (navMobileBtn && navLinksMenu) {
    navMobileBtn.addEventListener('click', () => {
      navLinksMenu.classList.toggle('open');
    });
  }

  // --- Mode Switching (Encrypt vs Decrypt) ---
  if (modeEncryptTab && modeDecryptTab) {
    modeEncryptTab.addEventListener('click', () => setMode('encrypt'));
    modeDecryptTab.addEventListener('click', () => setMode('decrypt'));
  }

  function setMode(mode) {
    currentMode = mode;
    if (currentModeInput) currentModeInput.value = mode;

    if (mode === 'encrypt') {
      modeEncryptTab.classList.add('active');
      modeDecryptTab.classList.remove('active');
      if (actionBtnText) actionBtnText.textContent = 'Encrypt Message';
      if (actionBtnIcon) actionBtnIcon.className = 'fas fa-bolt';
      if (messageInput) messageInput.placeholder = 'Enter plaintext to encrypt...';
    } else {
      modeDecryptTab.classList.add('active');
      modeEncryptTab.classList.remove('active');
      if (actionBtnText) actionBtnText.textContent = 'Decrypt Message';
      if (actionBtnIcon) actionBtnIcon.className = 'fas fa-unlock';
      if (messageInput) messageInput.placeholder = 'Enter ciphertext to decrypt...';
    }

    updateAlphabetVisualization(currentShift);
    updateHowItWorksCard();
  }

  // --- Shift Key Slider & Stepper Synchronization ---
  if (shiftSlider) {
    shiftSlider.addEventListener('input', (e) => {
      setShift(parseInt(e.target.value, 10));
    });
  }

  if (stepperMinusBtn) {
    stepperMinusBtn.addEventListener('click', () => {
      if (currentShift > 1) setShift(currentShift - 1);
    });
  }

  if (stepperPlusBtn) {
    stepperPlusBtn.addEventListener('click', () => {
      if (currentShift < 25) setShift(currentShift + 1);
    });
  }

  presetChips.forEach(chip => {
    chip.addEventListener('click', () => {
      const presetVal = parseInt(chip.getAttribute('data-shift'), 10);
      if (!isNaN(presetVal)) setShift(presetVal);
    });
  });

  function setShift(val) {
    currentShift = Math.max(1, Math.min(25, val));
    if (shiftSlider) {
      shiftSlider.value = currentShift;
      const percent = ((currentShift - 1) / (25 - 1)) * 100;
      shiftSlider.style.setProperty('--slider-percent', `${percent}%`);
    }
    if (shiftBadge) shiftBadge.textContent = currentShift;

    updateAlphabetVisualization(currentShift);
    updateHowItWorksCard();
  }

  // --- Character Counter & Clear Input ---
  if (messageInput) {
    messageInput.addEventListener('input', () => {
      const len = messageInput.value.length;
      if (charCounter) {
        charCounter.textContent = `${len} / 500`;
        charCounter.classList.toggle('near-limit', len >= 450 && len < 500);
        charCounter.classList.toggle('at-limit', len >= 500);
      }
      updateHowItWorksCard();
    });
  }

  if (clearInputBtn && messageInput) {
    clearInputBtn.addEventListener('click', () => {
      messageInput.value = '';
      if (charCounter) charCounter.textContent = '0 / 500';
      updateHowItWorksCard();
      messageInput.focus();
    });
  }

  // --- Client-side Quick Caesar Cipher for Live Preview / Demonstration ---
  function localCaesar(text, shift, decryptMode = false) {
    if (!text) return '';
    const k = (decryptMode ? (26 - (shift % 26)) : shift) % 26;
    return text.split('').map(char => {
      const code = char.charCodeAt(0);
      if (code >= 65 && code <= 90) {
        return String.fromCharCode(((code - 65 + k) % 26) + 65);
      } else if (code >= 97 && code <= 122) {
        return String.fromCharCode(((code - 97 + k) % 26) + 97);
      }
      return char;
    }).join('');
  }

  // --- Interactive Alphabet Visualization ---
  function updateAlphabetVisualization(shift) {
    if (!alphabetOriginalRow || !alphabetShiftedRow) return;

    alphabetOriginalRow.innerHTML = '';
    alphabetShiftedRow.innerHTML = '';

    const shiftedUpper = UPPERCASE.slice(shift) + UPPERCASE.slice(0, shift);

    // Show first 13 letters for sleek card view on all screens
    const displayCount = 13;
    for (let i = 0; i < displayCount; i++) {
      const origChar = UPPERCASE[i];
      const shiftChar = shiftedUpper[i];

      const origPill = document.createElement('div');
      origPill.className = 'letter-pill letter-pill-original';
      origPill.textContent = origChar;
      origPill.setAttribute('data-index', i);

      const shiftPill = document.createElement('div');
      shiftPill.className = 'letter-pill letter-pill-shifted';
      shiftPill.textContent = shiftChar;
      shiftPill.setAttribute('data-index', i);

      // Interactive hover link
      origPill.addEventListener('mouseenter', () => {
        shiftPill.style.transform = 'scale(1.25)';
        shiftPill.style.boxShadow = '0 0 14px #00F0FF';
      });
      origPill.addEventListener('mouseleave', () => {
        shiftPill.style.transform = '';
        shiftPill.style.boxShadow = '';
      });

      alphabetOriginalRow.appendChild(origPill);
      alphabetShiftedRow.appendChild(shiftPill);
    }

    if (alphabetExplanatoryText) {
      if (currentMode === 'encrypt') {
        alphabetExplanatoryText.textContent = `Each letter is shifted by ${shift} position${shift > 1 ? 's' : ''} forward.`;
      } else {
        alphabetExplanatoryText.textContent = `Each letter is shifted by ${shift} position${shift > 1 ? 's' : ''} backward.`;
      }
    }
  }

  // --- Dynamic "How It Works" Card ---
  function updateHowItWorksCard() {
    if (!howPlaintext || !howShift || !howCiphertext) return;

    let sampleText = (messageInput && messageInput.value.trim()) || 'HELLO';
    if (sampleText.length > 8) sampleText = sampleText.substring(0, 8);

    if (currentMode === 'encrypt') {
      howPlaintext.textContent = sampleText.toUpperCase();
      howShift.textContent = `+${currentShift}`;
      howCiphertext.textContent = localCaesar(sampleText, currentShift, false).toUpperCase();
    } else {
      howPlaintext.textContent = sampleText.toUpperCase();
      howShift.textContent = `-${currentShift}`;
      howCiphertext.textContent = localCaesar(sampleText, currentShift, true).toUpperCase();
    }
  }

  // --- Encryption / Decryption Execution ---
  if (actionButton) {
    actionButton.addEventListener('click', async (e) => {
      e.preventDefault();

      const message = messageInput ? messageInput.value.trim() : '';
      if (!message) {
        showToast('Please enter a message to process.', 'warning');
        if (messageInput) messageInput.focus();
        return;
      }

      actionButton.disabled = true;
      actionButton.style.opacity = '0.7';

      const endpoint = currentMode === 'encrypt' ? '/encrypt' : '/decrypt';

      try {
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
          },
          body: JSON.stringify({
            message: message,
            shift: currentShift
          })
        });

        const data = await response.json();

        if (response.ok && data.success) {
          // Display output
          if (outputDisplay) outputDisplay.textContent = data.result_message;
          if (outputSection) outputSection.style.display = 'flex';

          showToast(`Message successfully ${currentMode}ed!`, 'success');

          // Add to session history list in UI
          prependSessionHistoryItem(data.original_message, data.result_message, currentMode, currentShift);
        } else {
          showToast(data.error || 'Operation failed.', 'error');
        }
      } catch (err) {
        console.error('Fetch error:', err);
        showToast('Server communication error. Please try again.', 'error');
      } finally {
        actionButton.disabled = false;
        actionButton.style.opacity = '1';
      }
    });
  }

  // --- Output Section Actions ---
  if (copyOutputBtn) {
    copyOutputBtn.addEventListener('click', () => {
      const text = outputDisplay ? outputDisplay.textContent : '';
      if (!text) return;

      navigator.clipboard.writeText(text).then(() => {
        showToast('Result copied to clipboard!', 'success');
      }).catch(() => {
        showToast('Unable to copy to clipboard.', 'error');
      });
    });
  }

  if (downloadOutputBtn) {
    downloadOutputBtn.addEventListener('click', () => {
      const text = outputDisplay ? outputDisplay.textContent : '';
      if (!text) return;

      const dateStr = new Date().toISOString().replace(/[:.]/g, '-');
      const filename = `caesar_${currentMode}_key${currentShift}_${dateStr.slice(0, 19)}.txt`;
      const fileContent = `========================================\nCaesar Cipher Academic Cryptography Tool\n========================================\nOperation : ${currentMode.toUpperCase()}\nShift Key : ${currentShift}\nDate/Time : ${new Date().toLocaleString()}\n\nOriginal Message:\n${messageInput ? messageInput.value : ''}\n\nProcessed Output:\n${text}\n========================================\n`;

      const blob = new Blob([fileContent], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

      showToast(`Downloaded as ${filename}`, 'info');
    });
  }

  if (clearOutputBtn) {
    clearOutputBtn.addEventListener('click', () => {
      if (outputDisplay) outputDisplay.textContent = '';
      if (outputSection) outputSection.style.display = 'none';
      showToast('Result cleared.', 'info');
    });
  }

  if (swapOutputBtn && messageInput && outputDisplay) {
    swapOutputBtn.addEventListener('click', () => {
      const currentOut = outputDisplay.textContent;
      if (!currentOut) return;

      messageInput.value = currentOut;
      charCounter.textContent = `${currentOut.length} / 500`;
      setMode(currentMode === 'encrypt' ? 'decrypt' : 'encrypt');
      showToast('Result swapped to input and mode toggled!', 'info');
    });
  }

  // --- Session History Helpers ---
  function prependSessionHistoryItem(orig, res, type, shift) {
    if (!sessionHistoryList) return;

    // Remove empty notice if present
    const emptyNotice = sessionHistoryList.querySelector('.empty-history-text');
    if (emptyNotice) emptyNotice.remove();

    const now = new Date();
    const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    const item = document.createElement('div');
    item.className = 'session-item';
    item.innerHTML = `
      <div class="session-left">
        <div class="session-arrow-badge ${type}">
          <i class="fas ${type === 'encrypt' ? 'fa-arrow-up' : 'fa-arrow-down'}"></i>
        </div>
        <div>
          <div class="session-text-snippet" title="${orig} → ${res}">${orig} → ${res}</div>
          <div class="session-meta-sub">${type === 'encrypt' ? 'Encrypted' : 'Decrypted'} • Key: ${shift}</div>
        </div>
      </div>
      <div class="session-time">${timeStr}</div>
    `;

    // Load back into input on click
    item.style.cursor = 'pointer';
    item.addEventListener('click', () => {
      if (messageInput) {
        messageInput.value = orig;
        setShift(shift);
        setMode(type);
      }
    });

    sessionHistoryList.insertBefore(item, sessionHistoryList.firstChild);

    // Keep max 2 visible in session widget matching reference layout
    while (sessionHistoryList.children.length > 2) {
      sessionHistoryList.removeChild(sessionHistoryList.lastChild);
    }
  }

  if (miniClearHistoryBtn) {
    miniClearHistoryBtn.addEventListener('click', async () => {
      try {
        const response = await fetch('/history/clear', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
          }
        });
        if (response.ok) {
          if (sessionHistoryList) {
            sessionHistoryList.innerHTML = '<div class="empty-history-text text-muted text-center py-2" style="font-size:0.85rem;">No recent operations.</div>';
          }
          showToast('History cleared.', 'info');
        }
      } catch (err) {
        console.error(err);
      }
    });
  }

  // --- Brute-force Demonstration Modal ---
  if (triggerBruteforceBtn) {
    triggerBruteforceBtn.addEventListener('click', () => {
      const textToCrack = (outputDisplay && outputDisplay.textContent) || (messageInput && messageInput.value) || '';
      if (!textToCrack.trim()) {
        showToast('Please enter or generate a ciphertext first.', 'warning');
        return;
      }
      openBruteforceModal(textToCrack);
    });
  }

  if (closeBruteforceModalBtn && bruteforceModal) {
    closeBruteforceModalBtn.addEventListener('click', () => {
      bruteforceModal.classList.remove('active');
    });
  }

  if (bruteforceVerifyBtn) {
    bruteforceVerifyBtn.addEventListener('click', () => {
      const currentCipher = bruteforceCiphertextDisplay.textContent;
      const known = bruteforceKnownInput.value.trim();
      executeBruteforce(currentCipher, known);
    });
  }

  function openBruteforceModal(ciphertext) {
    if (!bruteforceModal) return;
    if (bruteforceCiphertextDisplay) bruteforceCiphertextDisplay.textContent = ciphertext;
    if (bruteforceKnownInput) bruteforceKnownInput.value = '';
    bruteforceModal.classList.add('active');
    executeBruteforce(ciphertext, '');
  }

  async function executeBruteforce(ciphertext, known) {
    if (!bruteforceResultsGrid) return;
    bruteforceResultsGrid.innerHTML = '<div class="text-center py-3 text-muted"><i class="fas fa-spinner fa-spin"></i> Calculating all 25 shift permutations...</div>';

    try {
      const response = await fetch('/bruteforce', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
          ciphertext: ciphertext,
          known_plaintext: known
        })
      });

      const data = await response.json();
      if (response.ok && data.success) {
        renderBruteforceGrid(data.results);
      } else {
        bruteforceResultsGrid.innerHTML = `<div class="text-danger p-2">${data.error || 'Failed to brute-force.'}</div>`;
      }
    } catch (err) {
      bruteforceResultsGrid.innerHTML = '<div class="text-danger p-2">Error connecting to brute-force analyzer.</div>';
    }
  }

  function renderBruteforceGrid(results) {
    bruteforceResultsGrid.innerHTML = '';
    results.forEach(item => {
      const row = document.createElement('div');
      row.className = `bruteforce-item ${item.is_match ? 'verified-match' : ''}`;
      row.innerHTML = `
        <div style="display:flex; align-items:center; gap:0.75rem;">
          <span class="key-pill-label">Shift Key ${item.key}</span>
          <span>${escapeHtml(item.decrypted_text)}</span>
        </div>
        <div>
          ${item.is_match ? '<span style="color:#10B981; font-weight:700;"><i class="fas fa-check-circle"></i> Verified Match</span>' : ''}
          <button class="output-action-btn ml-2" style="padding:0.2rem 0.5rem; font-size:0.75rem;" title="Copy this decryption" onclick="navigator.clipboard.writeText('${escapeHtml(item.decrypted_text)}');">Copy</button>
        </div>
      `;
      bruteforceResultsGrid.appendChild(row);
    });
  }

  function escapeHtml(str) {
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  // --- Toast Notification System ---
  function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = 'cyber-toast';
    let iconClass = 'fa-info-circle';
    if (type === 'success') iconClass = 'fa-check-circle';
    if (type === 'warning') iconClass = 'fa-exclamation-triangle';
    if (type === 'error') iconClass = 'fa-times-circle';

    toast.innerHTML = `<i class="fas ${iconClass}"></i><span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      setTimeout(() => toast.remove(), 300);
    }, 3500);
  }

  // Initial render calls
  setShift(3);
  updateAlphabetVisualization(3);
  updateHowItWorksCard();
});
