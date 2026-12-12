// TaskBoard – frontend: fetch() + DOM, bez przeładowania strony.
'use strict';

const API_URL = '/api/tasks/';

// ---------- stan aplikacji ----------
let tasks = [];            // tablica obiektów {id, title, completed, created_at}
let currentFilter = 'all'; // 'all' | 'active' | 'completed'

// ---------- elementy DOM ----------
const form = document.getElementById('task-form');
const titleInput = document.getElementById('task-title');
const submitButton = document.getElementById('task-submit');
const taskList = document.getElementById('task-list');
const emptyInfo = document.getElementById('task-empty');
const messageBox = document.getElementById('message');
const filterButtons = document.querySelectorAll('.filter-button');
const countTotal = document.getElementById('count-total');
const countActive = document.getElementById('count-active');
const countCompleted = document.getElementById('count-completed');

// ---------- komunikaty ----------
let messageTimer = null;

function showMessage(text, type = 'error') {
    clearTimeout(messageTimer);
    messageBox.textContent = text;
    messageBox.className = `task-message task-message-${type}`;
    messageBox.hidden = false;
    // komunikaty o sukcesie znikają same, błędy zostają do następnej akcji
    if (type === 'success') {
        messageTimer = setTimeout(hideMessage, 3000);
    }
}

function hideMessage() {
    messageBox.hidden = true;
    messageBox.textContent = '';
}

// ---------- komunikacja z API ----------
function getCsrfToken() {
    const field = form.querySelector('input[name="csrfmiddlewaretoken"]');
    return field ? field.value : '';
}

// Wspólna obsługa żądań: fetch() nie odrzuca obietnicy przy 4xx/5xx,
// więc sprawdzamy response.ok i wyciągamy komunikat błędu z JSON-a.
async function apiRequest(url, method = 'GET', body = null) {
    const options = { method, headers: { Accept: 'application/json' } };
    if (method !== 'GET') {
        options.headers['X-CSRFToken'] = getCsrfToken();
    }
    if (body !== null) {
        options.headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(body);
    }

    let response;
    try {
        response = await fetch(url, options);
    } catch (networkError) {
        throw new Error('Brak połączenia z serwerem. Sprawdź, czy aplikacja Django działa.');
    }

    let data = null;
    try {
        data = await response.json();
    } catch (parseError) {
        data = null;
    }

    if (!response.ok) {
        const reason = data && data.error ? data.error : `kod HTTP ${response.status}`;
        throw new Error(`Błąd serwera: ${reason}`);
    }
    return data;
}

// ---------- pobieranie ----------
async function loadTasks() {
    try {
        tasks = await apiRequest(API_URL);
        renderTasks();
    } catch (error) {
        emptyInfo.textContent = 'Nie udało się pobrać zadań.';
        emptyInfo.hidden = false;
        showMessage(error.message);
    }
}

// ---------- filtrowanie i liczniki ----------
function getFilteredTasks() {
    if (currentFilter === 'active') {
        return tasks.filter((task) => !task.completed);
    }
    if (currentFilter === 'completed') {
        return tasks.filter((task) => task.completed);
    }
    return tasks;
}

function updateSummary() {
    const completed = tasks.filter((task) => task.completed).length;
    countTotal.textContent = tasks.length;
    countCompleted.textContent = completed;
    countActive.textContent = tasks.length - completed;
}

function setFilter(filter) {
    currentFilter = filter;
    filterButtons.forEach((button) => {
        const active = button.dataset.filter === filter;
        button.classList.toggle('is-active', active);
        button.setAttribute('aria-pressed', String(active));
    });
    renderTasks();
}

// ---------- renderowanie ----------
function formatDate(isoString) {
    return new Date(isoString).toLocaleString('pl-PL', {
        day: '2-digit', month: '2-digit', year: 'numeric',
        hour: '2-digit', minute: '2-digit',
    });
}

function createTaskElement(task) {
    const item = document.createElement('li');
    item.className = 'task-item';
    item.classList.toggle('is-completed', task.completed);
    item.dataset.id = task.id;

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'task-check';
    checkbox.checked = task.completed;
    checkbox.setAttribute('aria-label', task.completed ? 'Oznacz jako aktywne' : 'Oznacz jako ukończone');
    checkbox.addEventListener('change', () => toggleTask(task.id));

    const body = document.createElement('div');
    body.className = 'task-body';

    const title = document.createElement('span');
    title.className = 'task-title';
    title.textContent = task.title; // treść od użytkownika -> tylko textContent

    const meta = document.createElement('span');
    meta.className = 'task-meta';
    meta.textContent = `${task.completed ? 'Ukończone' : 'Aktywne'} · dodano ${formatDate(task.created_at)}`;

    body.append(title, meta);

    const toggleButton = document.createElement('button');
    toggleButton.type = 'button';
    toggleButton.className = 'task-button';
    toggleButton.textContent = task.completed ? 'Przywróć' : 'Ukończ';
    toggleButton.addEventListener('click', () => toggleTask(task.id));

    const deleteButton = document.createElement('button');
    deleteButton.type = 'button';
    deleteButton.className = 'task-button task-button-danger';
    deleteButton.textContent = 'Usuń';
    deleteButton.addEventListener('click', () => deleteTask(task.id));

    item.append(checkbox, body, toggleButton, deleteButton);
    return item;
}

function renderTasks() {
    const visible = getFilteredTasks();
    taskList.replaceChildren(...visible.map(createTaskElement));

    if (visible.length === 0) {
        const emptyTexts = {
            all: 'Brak zadań. Dodaj pierwsze zadanie powyżej.',
            active: 'Brak aktywnych zadań.',
            completed: 'Brak ukończonych zadań.',
        };
        emptyInfo.textContent = emptyTexts[currentFilter];
        emptyInfo.hidden = false;
    } else {
        emptyInfo.hidden = true;
    }
    updateSummary();
}

// ---------- operacje ----------
function setItemBusy(id, busy) {
    const item = taskList.querySelector(`[data-id="${id}"]`);
    if (item) {
        item.querySelectorAll('button, input').forEach((el) => { el.disabled = busy; });
    }
}

async function addTask(event) {
    event.preventDefault();
    const title = titleInput.value.trim();

    // walidacja po stronie klienta
    if (!title) {
        titleInput.setAttribute('aria-invalid', 'true');
        showMessage('Wpisz treść zadania – nie można dodać pustego zadania.', 'warning');
        titleInput.focus();
        return;
    }

    submitButton.disabled = true;
    try {
        const created = await apiRequest(API_URL, 'POST', { title });
        tasks.unshift(created);
        form.reset();
        titleInput.removeAttribute('aria-invalid');
        // nowe zadanie jest aktywne – pokaż je, jeśli filtr "Ukończone" by je ukrył
        if (currentFilter === 'completed') {
            setFilter('all');
        } else {
            renderTasks();
        }
        showMessage('Dodano zadanie.', 'success');
    } catch (error) {
        showMessage(error.message);
    } finally {
        submitButton.disabled = false;
        titleInput.focus();
    }
}

async function toggleTask(id) {
    const task = tasks.find((t) => t.id === id);
    if (!task) return;

    setItemBusy(id, true);
    try {
        const updated = await apiRequest(`${API_URL}${id}/`, 'PATCH', { completed: !task.completed });
        tasks = tasks.map((t) => (t.id === id ? updated : t));
        hideMessage();
    } catch (error) {
        showMessage(error.message);
    }
    // render przywraca też stan checkboxa, gdy zapis się nie udał
    renderTasks();
}

async function deleteTask(id) {
    setItemBusy(id, true);
    try {
        await apiRequest(`${API_URL}${id}/`, 'DELETE');
        tasks = tasks.filter((t) => t.id !== id);
        showMessage('Usunięto zadanie.', 'success');
    } catch (error) {
        showMessage(error.message);
    }
    renderTasks();
}

// ---------- zdarzenia ----------
form.addEventListener('submit', addTask);

titleInput.addEventListener('input', () => {
    if (titleInput.value.trim()) {
        titleInput.removeAttribute('aria-invalid');
    }
});

filterButtons.forEach((button) => {
    button.addEventListener('click', () => setFilter(button.dataset.filter));
});

document.addEventListener('DOMContentLoaded', loadTasks);
