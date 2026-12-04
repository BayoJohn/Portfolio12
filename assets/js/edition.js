(function () {
  'use strict';

  const stream = document.querySelector('[data-post-stream]');
  if (!stream) return;
  const feed = stream.querySelector('[data-edition-feed]');
  const more = stream.querySelector('[data-edition-more]');
  const status = stream.querySelector('[data-edition-status]');
  const density = stream.querySelector('[data-feed-density]');
  const stories = Array.from(feed.querySelectorAll('.feed-card'));

  function setDensity(compact) {
    stream.classList.toggle('stream-compact', compact);
    density.setAttribute('aria-pressed', String(compact));
  }

  if (stories.length) {
    density.hidden = false;
    try { setDensity(localStorage.getItem('feed-density') === 'compact'); } catch (error) {}
    density.addEventListener('click', () => {
      const compact = density.getAttribute('aria-pressed') !== 'true';
      setDensity(compact);
      try { localStorage.setItem('feed-density', compact ? 'compact' : 'comfortable'); } catch (error) {}
    });
  }

  if (window.isSecureContext && (navigator.share || navigator.clipboard)) {
    stream.querySelectorAll('[data-copy-story]').forEach(button => { button.hidden = false; });
    stream.addEventListener('click', async event => {
      const button = event.target.closest('[data-copy-story]');
      if (!button) return;
      const url = new URL(button.dataset.copyStory, window.location.origin).href;
      try {
        if (navigator.share) {
          await navigator.share({url});
        } else {
          await navigator.clipboard.writeText(url);
          status.textContent = 'Article link copied.';
          button.textContent = 'Link copied';
        }
      } catch (error) {
        if (error.name !== 'AbortError') status.textContent = 'Could not share the article link.';
      }
    });
  }

  stream.querySelectorAll('.post-menu').forEach(menu => {
    menu.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || !menu.open) return;
      event.stopPropagation();
      menu.open = false;
      menu.querySelector('summary').focus();
    });
  });

  const batchSize = 8;
  let shown = batchSize;
  if (stories.length <= shown) return;
  stories.slice(shown).forEach(story => { story.hidden = true; });
  more.hidden = false;
  more.addEventListener('click', () => {
    const next = Math.min(shown + batchSize, stories.length);
    stories.slice(shown, next).forEach(story => { story.hidden = false; });
    stories[shown].querySelector('.post-content h3 a').focus();
    shown = next;
    more.hidden = shown === stories.length;
    status.textContent = 'Showing ' + shown + ' of ' + stories.length + ' articles.';
  });
}());
