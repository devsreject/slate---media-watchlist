console.log('script loaded');
let selectedImdbId = null;
let pendingChanges = {};

function renderWatchlists(watchlists) {
  const container = document.getElementById('watchlist-options');
  container.innerHTML = '';
  pendingChanges = {};

  watchlists.forEach(w => {
    const label = document.createElement('label');

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.checked = w.contains_media;
    checkbox.dataset.watchlistId = w.watchlist_id;
    checkbox.dataset.mediaId = w.media_id;
    checkbox.dataset.originalState = w.contains_media;

    checkbox.onchange = () => {
      pendingChanges[w.watchlist_id] = {
        checked: checkbox.checked,
        watchlist_id: w.watchlist_id,
        media_id: w.media_id,
        original: w.contains_media
      };
    };

    label.appendChild(checkbox);
    label.appendChild(document.createTextNode(w.watchlist_name));
    container.appendChild(label);
  });
}

async function saveChanges() {
  for (const watchlist_id in pendingChanges) {
    const change = pendingChanges[watchlist_id];

    if (change.checked && !change.original) {
      await fetch('/api/save_media', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ imdb_id: selectedImdbId, watchlist_id: change.watchlist_id })
      });
    } else if (!change.checked && change.original) {
      await fetch('/api/remove_media', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ watchlist_id: change.watchlist_id, media_id: change.media_id })
      });
    }
  }
  closeModal();
}

async function openWatchlistModal(event, imdbId) {
  console.log('modal opened', imdbId);
  event.preventDefault();
  selectedImdbId = imdbId;

  const response = await fetch(`/api/get_watchlists?imdb_id=${imdbId}`);
  const watchlists = await response.json();
  renderWatchlists(watchlists);

  document.getElementById('watchlist-modal').classList.add('open');
}

function closeModal() {
  document.getElementById('watchlist-modal').classList.remove('open');
  document.getElementById('create-watchlist-form').style.display = 'none';
  document.getElementById('new-watchlist-name').value = '';
  selectedImdbId = null;
  pendingChanges = {};
}

function toggleCreateForm() {
  const form = document.getElementById('create-watchlist-form');
  form.style.display = form.style.display === 'none' ? 'block' : 'none';
}

async function createAndAdd() {
  const name = document.getElementById('new-watchlist-name').value.trim();
  if (!name) return;

  const response = await fetch('/create_watchlist', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ watchlist_name: name })
  });

  if (response.ok) {
    document.getElementById('new-watchlist-name').value = '';
    document.getElementById('create-watchlist-form').style.display = 'none';

    const refreshed = await fetch(`/api/get_watchlists?imdb_id=${selectedImdbId}`);
    const watchlists = await refreshed.json();
    renderWatchlists(watchlists);
  }
}