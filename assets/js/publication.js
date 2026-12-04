(function () {
  'use strict';

  const menu = document.querySelector('[data-nav-toggle]');
  const navigation = document.getElementById('site-navigation');
  const mobile = window.matchMedia('(max-width: 860px)');

  if (menu && navigation) {
    let desktopOpen = true;
    try { desktopOpen = localStorage.getItem('site-navigation') !== 'collapsed'; } catch (error) {}

    function setNavigation(open) {
      menu.setAttribute('aria-expanded', String(open));
      navigation.hidden = !open;
    }

    function syncNavigation() {
      if (mobile.matches && navigation.contains(document.activeElement)) menu.focus();
      setNavigation(!mobile.matches && desktopOpen);
    }

    menu.hidden = false;
    syncNavigation();
    menu.addEventListener('click', function () {
      const open = navigation.hidden;
      setNavigation(open);
      if (mobile.matches) {
        if (open) navigation.querySelector('a').focus();
      } else {
        desktopOpen = open;
        try { localStorage.setItem('site-navigation', open ? 'expanded' : 'collapsed'); } catch (error) {}
      }
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && mobile.matches && !navigation.hidden) {
        setNavigation(false);
        menu.focus();
      }
    });
    document.addEventListener('click', function (event) {
      if (mobile.matches && !navigation.hidden && !navigation.contains(event.target) && !menu.contains(event.target)) {
        if (navigation.contains(document.activeElement)) menu.focus();
        setNavigation(false);
      }
    });
    navigation.addEventListener('click', function (event) {
      const link = event.target.closest('a');
      if (!mobile.matches || !link || !link.hash || link.pathname !== window.location.pathname) return;
      setNavigation(false);
      menu.focus({ preventScroll: true });
    });
    mobile.addEventListener('change', syncNavigation);
  }

  const accountRegion = document.querySelector('[data-app-account]');
  if (accountRegion) {
    fetch('/account/status/', { cache: 'no-store', credentials: 'same-origin' })
      .then(response => response.ok ? response.json() : null)
      .then(account => {
        if (!account) return;
        function accountLink(label, path, className) {
          const link = document.createElement('a');
          link.href = path;
          link.textContent = label;
          if (className) link.className = className;
          return link;
        }
        if (!account.enabled || account.signedIn) accountRegion.replaceChildren();
        if ((account.memberPublishing || account.canCreate) && !accountRegion.querySelector('.app-create')) {
          const destination = account.memberPublishing
            ? (account.signedIn ? '/account/articles/new/' : '/account/sign-in/?next=create')
            : '/admin/articles/new/';
          const create = accountLink('Create article', destination, 'app-create');
          create.setAttribute('aria-label', 'Create article');
          const icon = document.createElement('i');
          icon.className = 'fas fa-plus';
          icon.setAttribute('aria-hidden', 'true');
          const label = document.createElement('span');
          label.textContent = 'Create';
          create.replaceChildren(icon, label);
          accountRegion.prepend(create);
        }
        if (!account.enabled) return;
        if (!account.signedIn) {
          if (accountRegion.querySelector(".app-sign-in")) return;
          accountRegion.append(
            accountLink('Log in', '/account/sign-in/', 'app-sign-in'),
            accountLink('Sign up', '/account/register/', 'app-join')
          );
          return;
        }
        const disclosure = document.createElement('details');
        const summary = document.createElement('summary');
        summary.textContent = 'Profile';
        const signOut = document.createElement('form');
        signOut.method = 'post';
        signOut.action = '/account/sign-out/';
        const submit = document.createElement('button');
        submit.textContent = 'Sign out';
        signOut.append(submit);
        disclosure.className = 'reader-account-menu';
        const actions = document.createElement('div');
        actions.className = 'reader-account-actions';
        if (account.memberPublishing) actions.append(accountLink('My Articles', '/account/articles/'));
        if (account.canCreate) actions.append(accountLink('Editorial Studio', '/admin/'));
        actions.append(accountLink('Account settings', '/account/settings/'), signOut);
        disclosure.append(summary, actions);
        disclosure.addEventListener('keydown', event => {
          if (event.key !== 'Escape' || !disclosure.open) return;
          event.stopPropagation();
          disclosure.open = false;
          summary.focus();
        });
        accountRegion.append(disclosure);
      })
      .catch(function () {});
  }

  const resources = document.getElementById('topic-resources');
  if (resources) {
    function revealResource() {
      const target = document.getElementById(location.hash.slice(1));
      if (target && resources.contains(target)) {
        resources.open = true;
        if (target !== resources) target.scrollIntoView();
      }
    }
    resources.open = new URLSearchParams(location.search).has('topic');
    revealResource();
    window.addEventListener('hashchange', revealResource);
  }

  var editionDate = document.querySelector('[data-edition-date]');
  if (editionDate) {
    var today = new Date();
    var month = String(today.getMonth() + 1).padStart(2, '0');
    var day = String(today.getDate()).padStart(2, '0');
    editionDate.dateTime = today.getFullYear() + '-' + month + '-' + day;
    editionDate.textContent = new Intl.DateTimeFormat('en', { dateStyle: 'full' }).format(today);
    editionDate.hidden = false;
  }

  var search = document.querySelector('.news-search-form');
  if (search) {
    var input = search.elements.q;
    var results = Array.from(document.querySelectorAll('#search-results .news-card'));
    var status = document.getElementById('search-status');

    function showResults() {
      var query = new URLSearchParams(window.location.search).get('q') || '';
      input.value = query;
      const globalSearch = document.getElementById('app-query');
      if (globalSearch) globalSearch.value = query;
      var terms = query.toLowerCase().trim().split(/\s+/);
      var count = 0;
      results.forEach(function (article) {
        var text = article.textContent.toLowerCase();
        article.hidden = !terms.every(function (term) { return text.includes(term); });
        if (!article.hidden) count++;
      });
      status.textContent = count === 1 ? '1 result found' : count + ' results found';
    }

    showResults();
  }

  var tickerToggle = document.querySelector('.editorial-ticker-toggle');
  if (tickerToggle) {
    var ticker = tickerToggle.closest('.editorial-ticker');
    ticker.classList.add('ticker-ready');
    tickerToggle.hidden = false;
    tickerToggle.addEventListener('click', function () {
      var paused = ticker.classList.toggle('ticker-paused');
      tickerToggle.textContent = paused ? 'Play ticker' : 'Pause ticker';
    });
  }

  var carousel = document.querySelector('.publication-carousel');
  if (carousel) setupCarousel(carousel);

  function setupCarousel(carousel) {
    var stage = carousel.querySelector('.carousel-stage');
    var slides = Array.from(stage.querySelectorAll('.carousel-slide'));
    var controls = stage.querySelector('.carousel-controls');
    var counter = controls.querySelector('.carousel-count');
    var status = stage.querySelector('.carousel-status');
    var thumbnailRow = carousel.querySelector('.carousel-thumbnails');
    var thumbnails = Array.from(thumbnailRow.querySelectorAll('button'));
    var index = 0;
    var touchStart;
    var swipeTime = -Infinity;

    function show(next) {
      next = (next + slides.length) % slides.length;
      if (next === index) return;

      var previous = slides[index];
      var active = slides[next];
      var photo = active.querySelector('.carousel-photo');
      if (photo.dataset.srcset) {
        photo.srcset = photo.dataset.srcset;
        delete photo.dataset.srcset;
      }

      thumbnails[index].removeAttribute('aria-current');
      thumbnails[next].setAttribute('aria-current', 'true');
      if (previous.contains(document.activeElement)) {
        thumbnails[next].focus({preventScroll: true});
      }
      previous.classList.remove('is-active');
      previous.inert = true;
      previous.setAttribute('aria-hidden', 'true');
      active.classList.add('is-active');
      active.inert = false;
      active.removeAttribute('aria-hidden');
      index = next;

      var current = index + 1;
      counter.textContent = String(current).padStart(2, '0') + ' / ' + String(slides.length).padStart(2, '0');
      status.textContent = thumbnails[index].dataset.label + ', slide ' + current + ' of ' + slides.length;
      var bounds = thumbnails[index].getBoundingClientRect();
      var rowBounds = thumbnailRow.getBoundingClientRect();
      if (bounds.left < rowBounds.left || bounds.right > rowBounds.right) {
        thumbnailRow.scrollLeft += bounds.left - rowBounds.left - 4;
      }
    }

    controls.querySelectorAll('button').forEach(function (button) {
      button.addEventListener('click', function () { show(index + Number(button.dataset.step)); });
    });
    thumbnails.forEach(function (button, target) {
      button.addEventListener('click', function () { show(target); });
    });
    carousel.addEventListener('keydown', function (event) {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      show(index + (event.key === 'ArrowLeft' ? -1 : 1));
      if (thumbnailRow.contains(event.target)) thumbnails[index].focus({preventScroll: true});
    });

    stage.addEventListener('pointerdown', function (event) {
      if (event.pointerType === 'touch' && event.isPrimary && !event.target.closest('button')) {
        touchStart = {id: event.pointerId, x: event.clientX, y: event.clientY};
      }
    });
    stage.addEventListener('pointercancel', function () { touchStart = null; });
    stage.addEventListener('pointerup', function (event) {
      if (!touchStart || touchStart.id !== event.pointerId) return;
      var horizontal = event.clientX - touchStart.x;
      var vertical = event.clientY - touchStart.y;
      touchStart = null;
      if (Math.abs(horizontal) > 45 && Math.abs(horizontal) > Math.abs(vertical) * 1.35) {
        swipeTime = event.timeStamp;
        show(index + (horizontal < 0 ? 1 : -1));
      }
    });
    stage.addEventListener('click', function (event) {
      if (event.detail > 0 && event.timeStamp - swipeTime < 400 && event.target.closest('a')) {
        event.preventDefault();
      }
    }, true);

    controls.hidden = false;
    thumbnailRow.hidden = false;
  }

  if (!navigator.clipboard) return;

  document.querySelectorAll('.article-body pre > code').forEach(function (code) {
    var block = document.createElement('div');
    block.className = 'code-block';
    var toolbar = document.createElement('div');
    toolbar.className = 'code-toolbar';
    var button = document.createElement('button');
    button.type = 'button';
    button.textContent = 'Copy code';
    var status = document.createElement('output');
    var timer;
    button.addEventListener('click', function () {
      navigator.clipboard.writeText(code.textContent).then(function () {
        status.textContent = 'Copied';
      }, function () {
        status.textContent = 'Could not copy';
      }).finally(function () {
        clearTimeout(timer);
        timer = setTimeout(function () { status.textContent = ''; }, 2500);
      });
    });
    toolbar.append(button, status);
    code.parentElement.before(block);
    block.append(toolbar, code.parentElement);
  });
}());
