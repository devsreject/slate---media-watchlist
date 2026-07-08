async function deleteWatchlist(watchlistId) {
    await fetch('/api/remove_watchlist', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ watchlist_id: watchlistId })
    });
    window.location.reload();
}