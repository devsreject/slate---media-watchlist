const cards = document.querySelectorAll('.media-card-wrapper');
const typeButtons = document.querySelectorAll('.filter-btn');
const genreSelect = document.getElementById('genre-select');

let activeType = 'all';
let activeGenre = 'all';

function applyFilters() {
    cards.forEach(card => {
        const cardType = card.dataset.type;
        const cardGenres = card.dataset.genres ? card.dataset.genres.split(',') : [];

        const typeMatch = activeType === 'all' || cardType === activeType;
        const genreMatch = activeGenre === 'all' || cardGenres.includes(activeGenre);

        card.style.display = (typeMatch && genreMatch) ? '' : 'none';
    });
}

typeButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        typeButtons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeType = btn.dataset.type;
        applyFilters();
    });
});

genreSelect.addEventListener('change', () => {
    activeGenre = genreSelect.value;
    applyFilters();
});

async function removeMedia(mediaId) {
    await fetch('/api/remove_media', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            watchlist_id: WATCHLIST_ID,
            media_id: mediaId
        })
    });
    window.location.reload();
}