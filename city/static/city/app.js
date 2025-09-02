// CSRF cookie helper (Django)
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return decodeURIComponent(parts.pop().split(';').shift());
  }
  const CSRF = getCookie('csrftoken');
  
  const CityTasks = (() => {
    const $ = (sel, root=document) => root.querySelector(sel);
    const $$ = (sel, root=document) => Array.from(root.querySelectorAll(sel));
  
    function initList() {
      const form = $('#filters');
      const list = $('#list');
      if (!form || !list) return;
  
      // restore last filters
      const saved = JSON.parse(localStorage.getItem('ct_filters') || '{}');
      if (saved.status) form.status.value = saved.status;
      if (saved.priority) form.priority.value = saved.priority;
      if (saved.category) form.category.value = saved.category;
  
      async function load(page=1) {
        const q = new URLSearchParams({
          status: form.status.value || '',
          priority: form.priority.value || '',
          category: form.category.value || '',
          page
        });
        localStorage.setItem('ct_filters', JSON.stringify({
          status: form.status.value, priority: form.priority.value, category: form.category.value
        }));
        const res = await fetch(`/api/requests/?${q}`);
        const data = await res.json();
        list.innerHTML = renderList(data);
  
        // pagination
        $$('.pager button', list).forEach(btn => {
          btn.addEventListener('click', () => load(parseInt(btn.dataset.page, 10)));
        });
      }
  
      // NEW: SLA counters
      async function loadCounters() {
        const el = $('#counters');
        if (!el) return;
        try {
          const res = await fetch('/api/requests/summary/');
          if (!res.ok) return;
          const c = await res.json();
          el.innerHTML = `
            <div class="chip">OK: <strong>${c.ok}</strong></div>
            <div class="chip">At-Risk: <strong>${c.at_risk}</strong></div>
            <div class="chip">Breached: <strong>${c.breached}</strong></div>
            <div class="chip">Resolved (Met): <strong>${c.met}</strong></div>
          `;
        } catch (_) { /* ignore in dev */ }
      }
  
      form.addEventListener('submit', (e) => { e.preventDefault(); load(1); });
      $('#applyFilters').addEventListener('click', (e) => { e.preventDefault(); load(1); });
  
      load(1);
      loadCounters(); // NEW
    }
  
    function renderList(data) {
      if (!data.results.length) return `<p class="muted">No matching requests.</p>`;
      const items = data.results.map(r => `
        <a class="row" href="/requests/${r.id}/">
          <div class="title">#${r.id} ${r.title}</div>
          <div class="meta">
            <span>${r.category}</span>
            <span>Priority: ${r.priority}</span>
            <span>Status: ${r.status.replace('_',' ')}</span>
            <span class="badge ${r.sla_state}">${r.sla_state.replace('_',' ')}</span>
          </div>
        </a>
      `).join('');
      const pager = (p, n) => `
        <div class="pager">
          ${Array.from({length:n}, (_,i)=>`<button data-page="${i+1}" ${i+1===p?'disabled':''}>${i+1}</button>`).join('')}
        </div>`;
      return items + pager(data.page, data.num_pages);
    }
  
    function initDetail(requestId) {
      const form = $('#statusForm');
      if (!form) return;
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const fd = new FormData(form);
        const res = await fetch(`/api/requests/${requestId}/updates/`, {
          method: 'POST',
          headers: {'X-CSRFToken': CSRF},
          body: fd
        });
        if (res.ok) location.reload();
        else alert('Update failed.');
      });
    }
  
    function initDashboard() {
      const container = document.getElementById('staffList');
      if (!container) return;
      container.innerHTML = `<p class="muted">Use the Requests page filters to drill down.
      You can add auto-triage/assignment here later.</p>`;
    }
  
    return { initList, initDetail, initDashboard };
  })();
  window.CityTasks = CityTasks;
  