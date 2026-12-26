(function () {
  'use strict';
  const DATA_URL = 'data/utsav-maharashtra-2027.json';
  const $ = id => document.getElementById(id);
  let calendarData = null;
  let activeFilter = 'all';

  const localDate = iso => {
    const [year, month, day] = iso.split('-').map(Number);
    return new Date(year, month - 1, day, 12);
  };
  const dateText = iso => localDate(iso).toLocaleDateString('en-IN', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
  });
  const esc = value => String(value == null ? '' : value).replace(/[&<>"']/g, c => ({
    '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
  }[c]));

  function selectedLocation() {
    return typeof currentLocation !== 'undefined' && currentLocation ? currentLocation : null;
  }
  function isMaharashtraSelected() {
    const location = selectedLocation();
    return !!location && location.state === 'Maharashtra' &&
      (!location.country || location.country === 'India' || location.country === 'IN');
  }
  function locationLabel() {
    const location = selectedLocation();
    if (!location) return 'No location selected';
    return [location.name, location.state].filter(Boolean).join(', ');
  }
  function updateScopeLabels() {
    const location = selectedLocation();
    const homeHeading = document.querySelector('#s-today .card.wide small');
    const intro = document.querySelector('.utsav-intro .note');
    if (homeHeading) homeHeading.textContent = isMaharashtraSelected()
      ? 'UPCOMING IN MAHARASHTRA · पुढील सण'
      : 'UTSAV DARSHAN · LOCATION COVERAGE';
    const scopeMessage = isMaharashtraSelected()
      ? 'Maharashtra observances · dates are referenced to Pune, 2027. Tithi-based dates may differ by city, sunrise convention or sampradaya. Selected location: ' + locationLabel() + '.'
      : 'This preview currently contains Maharashtra observances only. Selected location: ' +
        locationLabel() + '. Choose a Maharashtra city to see this regional festival list. We will add matching festival calendars for other states separately.';
    if (intro) intro.textContent = scopeMessage;
    const home = $('today-utsav-list');
    if (home && !isMaharashtraSelected()) {
      home.innerHTML = '<div class="utsav-empty">' + esc(scopeMessage) + '</div>';
    }
    const list = $('utsav-list');
    if (list && !isMaharashtraSelected()) {
      list.innerHTML = '<div class="utsav-empty">' + esc(scopeMessage) + '</div>';
    }
  }

  function eventCard(event, index) {
    const date = localDate(event.date);
    return '<button type="button" class="utsav-item" data-utsav-index="' + index + '">' +
      '<span class="utsav-date"><b>' + date.getDate() + '</b><small>' +
      date.toLocaleDateString('en-IN', {month:'short'}) + '</small></span>' +
      '<span><strong>' + esc(event.name) + '</strong><span class="mr-name">' +
      esc(event.mr) + '</span><span class="utsav-meta">' + esc(event.tithi) +
      ' · ' + esc(event.category.toUpperCase()) + '</span></span></button>';
  }

  function showDetails(event) {
    const target = $('utsav-detail');
    if (!target) return;
    target.innerHTML = '<b>' + esc(event.name) + '</b><div class="mr-name">' +
      esc(event.mr) + '</div><div class="utsav-meta">' + dateText(event.date) +
      ' · ' + esc(event.tithi) + '</div><p class="note" style="margin:10px 0 0">' +
      esc(event.description) + '</p>';
  }

  function renderLists() {
    if (!calendarData) return;
    if (!isMaharashtraSelected()) { updateScopeLabels(); return; }
    const events = calendarData.events;
    const list = $('utsav-list');
    if (list) {
      const visible = events.map((event, index) => ({event, index}))
        .filter(x => activeFilter === 'all' || x.event.category === activeFilter);
      list.innerHTML = visible.length
        ? visible.map(x => eventCard(x.event, x.index)).join('')
        : '<div class="utsav-empty">No observances in this category in this sample.</div>';
    }
    const home = $('today-utsav-list');
    if (home) {
      const today = new Date(); today.setHours(0,0,0,0);
      const upcoming = events.map((event, index) => ({event, index}))
        .filter(x => localDate(x.event.date) >= today).slice(0,3);
      home.innerHTML = upcoming.length
        ? upcoming.map(x => eventCard(x.event, x.index)).join('')
        : '<div class="utsav-empty">No upcoming observances in this sample calendar.</div>';
    }
    updateScopeLabels();
  }

  function renderCalendarAnnotations() {
    if (!calendarData || !$('cal')) return;
    const cells = $('cal').querySelectorAll('.cell');
    cells.forEach(cell => {
      cell.querySelectorAll('.festival-dot').forEach(dot => dot.remove());
      cell.classList.remove('has-utsav');
      if (!isMaharashtraSelected()) return;
      const day = String(Number(cell.dataset.d)).padStart(2, '0');
      const iso = cur.getFullYear() + '-' + String(cur.getMonth() + 1).padStart(2, '0') + '-' + day;
      const matches = calendarData.events.filter(event => event.date === iso);
      if (!matches.length) return;
      cell.classList.add('has-utsav');
      const marker = document.createElement('span');
      marker.className = 'festival-dot';
      marker.textContent = matches[0].mr;
      cell.appendChild(marker);
      cell.title = matches.map(event => event.name + ' — ' + event.mr).join('\n');
      cell.setAttribute('aria-label', 'Day ' + Number(day) + ': ' +
        matches.map(event => event.name).join(', '));
    });
  }

  function bindUI() {
    const filters = $('utsav-filters');
    if (filters) filters.addEventListener('click', event => {
      const button = event.target.closest('[data-utsav-filter]');
      if (!button) return;
      activeFilter = button.dataset.utsavFilter;
      filters.querySelectorAll('[data-utsav-filter]').forEach(item =>
        item.setAttribute('aria-pressed', String(item === button)));
      renderLists();
    });

    document.addEventListener('click', event => {
      const button = event.target.closest('[data-utsav-index]');
      if (!button || !calendarData || !isMaharashtraSelected()) return;
      const item = calendarData.events[Number(button.dataset.utsavIndex)];
      if (!item) return;
      showDetails(item);
      if ($('s-utsav') && !$('s-utsav').classList.contains('on') &&
          typeof activateScreen === 'function') activateScreen('utsav');
    });

    const calendar = $('cal');
    if (calendar) calendar.addEventListener('click', event => {
      const cell = event.target.closest('.cell');
      if (!cell || !calendarData || !isMaharashtraSelected()) return;
      const iso = cur.getFullYear() + '-' + String(cur.getMonth()+1).padStart(2,'0') +
        '-' + String(Number(cell.dataset.d)).padStart(2,'0');
      const item = calendarData.events.find(entry => entry.date === iso);
      if (item) showDetails(item);
    });

    document.querySelectorAll('.nav button[data-s="utsav"]').forEach(button =>
      button.addEventListener('click', renderLists));
    const locationButton = $('locb');
    if (locationButton) locationButton.addEventListener('click', () =>
      setTimeout(() => { updateScopeLabels(); renderLists(); renderCalendarAnnotations(); }, 0));
  }

  async function init() {
    bindUI();
    try {
      const response = await fetch(DATA_URL, {cache:'no-cache'});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      calendarData = await response.json();
      if (!calendarData || !Array.isArray(calendarData.events)) throw new Error('Invalid event data');
      const originalCalendar = window.cal;
      if (typeof originalCalendar === 'function') {
        window.cal = function () {
          originalCalendar();
          renderCalendarAnnotations();
        };
      }
      renderLists();
      renderCalendarAnnotations();
      updateScopeLabels();
      // The location picker calls setLoc for GPS and manual selection.
      const originalSetLoc = window.setLoc;
      if (typeof originalSetLoc === 'function') {
        window.setLoc = function () {
          const result = originalSetLoc.apply(this, arguments);
          renderLists();
          renderCalendarAnnotations();
          return result;
        };
      }
      const locationPicker = $('sw');
      if (locationPicker) locationPicker.addEventListener('click', () =>
        setTimeout(() => { renderLists(); renderCalendarAnnotations(); }, 0));
    } catch (error) {
      const message = 'Utsav Darshan data could not be loaded. Refresh the page to try again.';
      if ($('utsav-list')) $('utsav-list').innerHTML = '<div class="utsav-empty">' + message + '</div>';
      if ($('today-utsav-list')) $('today-utsav-list').textContent = message;
      console.error('[Utsav Darshan]', error);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();