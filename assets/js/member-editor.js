(function () {
  'use strict';

  const form = document.querySelector('[data-member-editor]');
  if (!form) return;
  const status = form.querySelector('[data-draft-status]');
  const buttons = Array.from(form.querySelectorAll('button[name="intent"]'));
  const fields = form.elements;
  let timer;
  let generation = 0;
  let saved = 0;
  let saving = false;

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(save, 1400);
  }

  async function save() {
    if (saving || saved === generation) return;
    const revision = generation;
    const data = new FormData(form);
    data.delete('image');
    data.delete('remove_image');
    saving = true;
    buttons.forEach(button => { button.disabled = true; });
    status.textContent = 'Saving draft…';
    try {
      const response = await fetch(form.action, {
        method: 'POST', body: data, headers: {'Accept': 'application/json'}, redirect: 'error'
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error);
      form.action = result.path;
      fields.version.value = result.version;
      history.replaceState(null, '', result.path);
      const deleteDraft = document.querySelector('[data-delete-draft]');
      if (deleteDraft) deleteDraft.hidden = false;
      saved = revision;
      status.textContent = fields.image.files.length || fields.remove_image?.checked
        ? 'Text saved. Use Save draft to apply the featured image change.'
        : 'Draft saved.';
      if (generation !== saved) schedule();
    } catch (error) {
      status.textContent = 'Auto-save paused. Use Save draft to retry, or check My Articles if the draft was already saved.';
    } finally {
      saving = false;
      buttons.forEach(button => { button.disabled = false; });
    }
  }

  form.addEventListener('input', () => {
    generation++;
    schedule();
  });
  form.addEventListener('submit', event => {
    if (saving) event.preventDefault();
    else clearTimeout(timer);
  });
}());
