(() => {
  const KEY = 'little-by-little.tasks.v1';
  const form = document.querySelector('#task-form');
  const titleInput = document.querySelector('#task-title');
  const dateInput = document.querySelector('#task-date');
  const list = document.querySelector('#task-list');
  const template = document.querySelector('#task-template');
  const empty = document.querySelector('#empty-state');
  const clearDone = document.querySelector('#clear-done');
  let tasks = readTasks();
  let filter = 'all';

  function readTasks() {
    try {
      const value = JSON.parse(localStorage.getItem(KEY) || '[]');
      return Array.isArray(value) ? value.filter(task => task && typeof task.id === 'string' && typeof task.title === 'string') : [];
    } catch { return []; }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(tasks)); }
    catch { announce('Could not save in this browser. Check your available storage.'); }
  }
  function announce(message) {
    let status = document.querySelector('#status-message');
    if (!status) {
      status = document.createElement('p'); status.id = 'status-message'; status.className = 'sr-only'; status.setAttribute('role', 'status');
      document.querySelector('.tasks-section').append(status);
    }
    status.textContent = message;
  }
  function formatDue(date) {
    if (!date) return '';
    const [year, month, day] = date.split('-').map(Number);
    const value = new Date(year, month - 1, day);
    const today = new Date(); today.setHours(0, 0, 0, 0);
    const tomorrow = new Date(today); tomorrow.setDate(today.getDate() + 1);
    const due = new Date(value); due.setHours(0, 0, 0, 0);
    if (due.getTime() === today.getTime()) return 'Due today';
    if (due.getTime() === tomorrow.getTime()) return 'Due tomorrow';
    return `Due ${new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: year !== today.getFullYear() ? 'numeric' : undefined }).format(value)}`;
  }
  function render() {
    list.replaceChildren();
    const visible = tasks.filter(task => filter === 'all' || (filter === 'open' ? !task.done : task.done));
    const today = new Date(); today.setHours(0, 0, 0, 0);
    visible.sort((a, b) => Number(a.done) - Number(b.done) || (a.due || '9999').localeCompare(b.due || '9999') || a.created - b.created);
    for (const task of visible) {
      const row = template.content.firstElementChild.cloneNode(true);
      row.classList.toggle('completed', task.done);
      const check = row.querySelector('.check-button');
      check.setAttribute('aria-label', task.done ? `Mark ${task.title} to do` : `Mark ${task.title} complete`);
      row.querySelector('.task-title').textContent = task.title;
      const dueText = row.querySelector('.task-due');
      dueText.textContent = formatDue(task.due);
      if (task.due && !task.done) {
        const [y, m, d] = task.due.split('-').map(Number);
        const due = new Date(y, m - 1, d); due.setHours(0, 0, 0, 0);
        if (due < today) { dueText.textContent = `Overdue · ${formatDue(task.due).replace(/^Due /, '')}`; dueText.classList.add('overdue'); }
      }
      check.addEventListener('click', () => { task.done = !task.done; save(); render(); announce(task.done ? 'Task marked complete.' : 'Task moved back to to do.'); });
      row.querySelector('.delete-button').addEventListener('click', () => { tasks = tasks.filter(item => item.id !== task.id); save(); render(); announce('Task deleted.'); });
      list.append(row);
    }
    const done = tasks.filter(task => task.done).length;
    document.querySelector('#task-count').textContent = tasks.length;
    document.querySelector('#count-all').textContent = tasks.length;
    document.querySelector('#count-open').textContent = tasks.length - done;
    document.querySelector('#count-done').textContent = done;
    empty.hidden = visible.length !== 0;
    if (!visible.length && tasks.length && filter !== 'all') {
      empty.querySelector('h3').textContent = filter === 'open' ? 'You’re all caught up.' : 'No finished tasks yet.';
      empty.querySelector('p').textContent = filter === 'open' ? 'Take a breath. Your list is clear.' : 'Each small step will show up here.';
    } else {
      empty.querySelector('h3').textContent = 'Nothing tugging at you.';
      empty.querySelector('p').textContent = 'Add a task above. You only need to figure out the next step.';
    }
    clearDone.hidden = done === 0;
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    const title = titleInput.value.trim();
    if (!title) { titleInput.focus(); return; }
    tasks.push({ id: crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`, title, due: dateInput.value, done: false, created: Date.now() });
    save(); form.reset(); filter = 'all'; updateFilters(); render(); titleInput.focus(); announce(`Added: ${title}`);
  });
  function updateFilters() {
    document.querySelectorAll('.filter').forEach(button => {
      const active = button.dataset.filter === filter;
      button.classList.toggle('active', active); button.setAttribute('aria-pressed', String(active));
    });
  }
  document.querySelectorAll('.filter').forEach(button => button.addEventListener('click', () => { filter = button.dataset.filter; updateFilters(); render(); }));
  clearDone.addEventListener('click', () => { tasks = tasks.filter(task => !task.done); save(); render(); announce('Completed tasks cleared.'); });
  render();
})();
