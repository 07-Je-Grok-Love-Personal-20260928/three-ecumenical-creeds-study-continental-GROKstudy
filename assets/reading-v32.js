(() => {
  const root = document.documentElement;
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

  function setUpTabs(map, selector, panelSelector, key) {
    const tabs = [...map.querySelectorAll(selector)];
    const panels = [...map.querySelectorAll(panelSelector)];
    if (!tabs.length) return;
    function select(index, focus = false) {
      for (const [i, tab] of tabs.entries()) {
        tab.tabIndex = i === index ? 0 : -1;
        tab.setAttribute('aria-selected', String(i === index));
        tab.classList.toggle('on', i === index);
      }
      for (const panel of panels) {
        const target = tabs[index].getAttribute('aria-controls');
        panel.hidden = target ? panel.id !== target : panel.dataset[key] !== tabs[index].dataset[key];
        panel.classList.toggle('hidden', panel.hidden);
      }
      if (focus) tabs[index].focus();
    }
    select(Math.max(0, tabs.findIndex(tab => tab.getAttribute('aria-selected') === 'true')));
    const list = tabs[0].closest('[role="tablist"]');
    list.addEventListener('click', event => {
      const i = tabs.indexOf(event.target.closest(selector));
      if (i >= 0) select(i);
    });
    list.addEventListener('keydown', event => {
      const i = tabs.indexOf(event.target);
      if (i < 0) return;
      const step = {ArrowRight: 1, ArrowLeft: -1}[event.key];
      const next = step ? (i + step + tabs.length) % tabs.length :
        event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : null;
      if (next === null) return;
      event.preventDefault();
      select(next, true);
    });
  }
  document.querySelectorAll('.mm32').forEach(map => setUpTabs(map, '[data-mm32]', '[role="tabpanel"]', 'mm32'));
  document.querySelectorAll('.mmap').forEach(map => setUpTabs(map, '.mmap-tab', '.mmap-pane', 'pane'));

  const scene = document.querySelector('.cities32');
  if (scene) {
    const buttons = [...scene.querySelectorAll('[data-scene]')];
    const stories = [...scene.querySelectorAll('[data-city]')];
    const show = (id, animate = false) => {
      for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.scene === id));
      for (const story of stories) {
        story.hidden = story.dataset.city !== id;
        if (!story.hidden && animate && !reducedMotion.matches) {
          story.animate([{opacity: .55, transform:'translateY(4px)'}, {opacity: 1, transform:'none'}], {duration: 170});
        }
      }
    };
    show('1');
    buttons.forEach(button => button.addEventListener('click', () => show(button.dataset.scene, true)));
    const film = scene.querySelector('video');
    film.closest('details').addEventListener('toggle', event => {
      if (event.currentTarget.open && !film.getAttribute('src')) {
        film.poster = film.dataset.poster;
        film.src = film.dataset.film;
      }
      if (!event.currentTarget.open) film.pause();
    });
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(entries => {
        if (!entries[0].isIntersecting) film.pause();
      });
      observer.observe(film);
    }
  }

  const markers = [...document.querySelectorAll('[data-mark-view]')];
  if (markers.length) {
    function markView(mode, persist) {
      root.dataset.mark32 = mode;
      for (const marker of markers) marker.setAttribute('aria-pressed', String(marker.dataset.markView === mode));
      if (persist) try { localStorage.setItem('ui.mark32', mode); } catch {}
    }
    let preference;
    try { preference = localStorage.getItem('ui.mark32'); } catch {}
    markView(markers.some(marker => marker.dataset.markView === preference) ? preference : 'all');
    for (const marker of markers) marker.addEventListener('click', () => {
      if (root.classList.contains('mkoff')) document.querySelector('[data-mktog]')?.click();
      markView(marker.dataset.markView, true);
    });
  }

  const dock = document.querySelector('.clean-dock');
  if (dock) {
    dock.querySelector('nav').addEventListener('click', event => {
      const action = event.target.closest('[data-clean-nav]')?.dataset.cleanNav;
      if (action === 'back') history.back();
      if (action === 'fwd') history.forward();
      dock.open = false;
    });
    document.querySelector('[data-print]').addEventListener('click', () => print());
  }
})();
