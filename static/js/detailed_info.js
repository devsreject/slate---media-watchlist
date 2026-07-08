let selectedImdbId = null;
let pendingChanges = {};

function renderWatchlists(watchlists) {
  console.log('renderWatchlists called', watchlists);
  const container = document.getElementById('watchlist-options');
  console.log('container:', container);
  container.innerHTML = '';
  pendingChanges = {};

  watchlists.forEach(w => {
    const label = document.createElement('label');
    label.style.display = 'block';
    label.style.marginBottom = '8px';

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.checked = w.contains_media;
    checkbox.style.marginRight = '8px';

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

async function openWatchlistModal(imdbId) {
  selectedImdbId = imdbId;

  const response = await fetch(`/api/get_watchlists?imdb_id=${imdbId}`);
  const watchlists = await response.json();
  renderWatchlists(watchlists);

  document.getElementById('watchlist-modal').style.display = 'block';
}

function closeModal() {
  document.getElementById('watchlist-modal').style.display = 'none';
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
  console.log('createAndAdd called, name:', name, 'selectedImdbId:', selectedImdbId);
  if (!name) return;
  console.log('past the name check, about to fetch');

  try {
    const response = await fetch('/create_watchlist', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ watchlist_name: name })
    });
    console.log('create status:', response.status);

    if (response.ok) {
      document.getElementById('new-watchlist-name').value = '';
      document.getElementById('create-watchlist-form').style.display = 'none';

      const refreshed = await fetch(`/api/get_watchlists?imdb_id=${selectedImdbId}`);
      const watchlists = await refreshed.json();
      console.log('watchlists received:', watchlists);
      renderWatchlists(watchlists);
      console.log('watchlist-options after render:', document.getElementById('watchlist-options').innerHTML);
      console.log('modal display:', document.getElementById('watchlist-modal').style.display);
    }
  } catch(err) {
    console.log('fetch error:', err);
  }
}