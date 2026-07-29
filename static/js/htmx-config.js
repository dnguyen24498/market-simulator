document.body.addEventListener('htmx:beforeRequest', (evt) => {
  const el = evt.detail.target;
  const saveStatus = el.querySelector('[data-save-status]');
  if (saveStatus) {
    saveStatus.textContent = 'Saving...';
    saveStatus.className = 'autosave-status saving';
  }
});

document.body.addEventListener('htmx:afterRequest', (evt) => {
  const el = evt.detail.target;
  const saveStatus = el.querySelector('[data-save-status]');
  if (saveStatus) {
    if (evt.detail.successful) {
      saveStatus.textContent = 'Saved just now';
      saveStatus.className = 'autosave-status saved';
    } else {
      saveStatus.textContent = 'Save failed — retry';
      saveStatus.className = 'autosave-status error';
    }
  }
});
