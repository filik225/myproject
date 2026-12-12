// LAB 4: pobieranie technologii z API Django przez fetch() i budowanie DOM.
'use strict';

const ITEMS_API_URL = '/api/items/';

const filtersForm = document.getElementById('api-filters');
const loadButton = document.getElementById('load-items');
const loadingInfo = document.getElementById('api-loading');
const messageBox = document.getElementById('api-message');
const summaryBox = document.getElementById('api-summary');
const resultsBox = document.getElementById('api-results');
const urlPreview = document.getElementById('api-url');

// ---------- budowanie adresu z filtrami ----------
function buildApiUrl() {
    const params = new URLSearchParams();
    new FormData(filtersForm).forEach((value, key) => {
        if (value) params.append(key, value); // puste pola = brak filtra
    });
    const query = params.toString();
    return query ? `${ITEMS_API_URL}?${query}` : ITEMS_API_URL;
}

// ---------- stan interfejsu ----------
function setLoading(isLoading) {
    loadingInfo.hidden = !isLoading;
    loadButton.disabled = isLoading;
    loadButton.textContent = isLoading ? 'Wczytywanie…' : 'Wczytaj dane';
}

function showMessage(text, type) {
    messageBox.textContent = text;
    messageBox.className = `api-status api-status-${type}`;
    messageBox.hidden = false;
}

function clearResults() {
    messageBox.hidden = true;
    summaryBox.hidden = true;
    resultsBox.replaceChildren();
}

// ---------- pobieranie ----------
async function loadItems(url = buildApiUrl()) {
    urlPreview.textContent = url;
    clearResults();
    setLoading(true);

    try {
        let response;
        try {
            response = await fetch(url, { headers: { Accept: 'application/json' } });
        } catch (networkError) {
            // fetch() odrzuca obietnicę tylko przy błędzie sieci / braku połączenia
            throw new Error('Brak połączenia z API. Sprawdź, czy serwer Django działa.');
        }

        // 4xx / 5xx NIE odrzucają obietnicy - trzeba sprawdzić response.ok
        if (!response.ok) {
            let reason = `HTTP ${response.status}`;
            try {
                const errorData = await response.json();
                if (errorData.error) reason += ` – ${errorData.error}`;
            } catch (parseError) {
                // odpowiedź z błędem nie była JSON-em - zostaje sam kod HTTP
            }
            throw new Error(`Serwer zwrócił błąd: ${reason}`);
        }

        const data = await response.json(); // JSON -> obiekt JavaScript
        renderItems(data.items);
    } catch (error) {
        showMessage(error.message, 'error');
    } finally {
        setLoading(false); // komunikat o ładowaniu znika po sukcesie i po błędzie
    }
}

// ---------- renderowanie ----------
function createElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text; // dane z API tylko przez textContent
    return element;
}

function formatDate(isoDate) {
    return new Date(isoDate).toLocaleDateString('pl-PL', {
        day: 'numeric', month: 'long', year: 'numeric',
    });
}

function createItemCard(item, index) {
    const card = createElement('a', 'project-card card-link api-card');
    card.href = item.detail_url;

    const number = String(index + 1).padStart(2, '0');
    card.append(
        createElement('div', 'project-number', `${number} / ${item.category}`),
        createElement('div', 'project-symbol', item.symbol),
        createElement('h3', '', item.name),
        createElement('p', '', item.description),
    );

    const tags = createElement('div', 'tag-list');
    tags.append(
        createElement('span', 'tag', item.category_label),
        createElement('span', 'tag', `Poziom ${item.skill_level}/5`),
        item.currently_learning
            ? createElement('span', 'tag tag-active', '● W trakcie nauki')
            : createElement('span', 'tag tag-muted', 'Opanowane'),
    );
    card.append(tags, createElement('p', 'api-card-date', `Nauka od ${formatDate(item.started_on)}`));
    return card;
}

function renderItems(items) {
    if (!Array.isArray(items) || items.length === 0) {
        showMessage('Brak rekordów spełniających wybrane kryteria.', 'empty');
        return;
    }
    summaryBox.textContent = `Pobrano z serwera: ${items.length} ${pluralRecords(items.length)}.`;
    summaryBox.hidden = false;
    resultsBox.replaceChildren(...items.map(createItemCard));
}

function pluralRecords(n) {
    if (n === 1) return 'rekord';
    const last = n % 10;
    const lastTwo = n % 100;
    return last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14) ? 'rekordy' : 'rekordów';
}

// ---------- zdarzenia ----------
filtersForm.addEventListener('submit', (event) => {
    event.preventDefault(); // bez przeładowania strony
    loadItems();
});

// po pierwszym wczytaniu zmiana filtra od razu pobiera dane ponownie
filtersForm.addEventListener('change', () => {
    if (urlPreview.textContent !== '—') loadItems();
});
