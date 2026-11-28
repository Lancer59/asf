(() => {
  const key = 'asf-theme';
  let theme = 'dark';
  try {
    theme = localStorage.getItem(key) === 'light' ? 'light' : 'dark';
  } catch (_) {
    // Keep the theme usable when browser storage is disabled.
  }

  const applyTheme = () => {
    document.documentElement.dataset.theme = theme;
    const themeColor = document.querySelector('meta[name="theme-color"]');
    if (themeColor) themeColor.content = theme === 'light' ? '#f4f7f8' : '#0a0d12';
    document.querySelectorAll('[data-theme-toggle]').forEach(button => {
      const nextTheme = theme === 'dark' ? 'light' : 'dark';
      button.textContent = theme === 'dark' ? '☀ Light' : '☾ Dark';
      button.setAttribute('aria-label', `Switch to ${nextTheme} theme`);
      button.setAttribute('aria-pressed', String(theme === 'light'));
    });
  };

  applyTheme();
  document.querySelectorAll('[data-theme-toggle]').forEach(button => {
    button.addEventListener('click', () => {
      theme = theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, theme); } catch (_) { /* Storage is optional. */ }
      applyTheme();
    });
  });
})();
