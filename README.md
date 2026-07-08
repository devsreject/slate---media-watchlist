# Slate

*A Flask-based movie and TV series watchlist application.*

## Overview

Slate is a Flask web application that allows users to create and manage personal watchlists for movies and TV series. It fetches media information from the OMDb API, including titles, posters, ratings, genres, and plot summaries, making it easy to organize what you want to watch.

## Technologies Used

- Python
- Flask
- SQLAlchemy
- SQLite
- HTML/CSS
- JavaScript
- OMDb API
- `omdb` Python package

## APIs & Libraries

This project uses the following external resources:

### OMDb API

Used to retrieve movie and TV series information.

https://www.omdbapi.com/

### `omdb` Python package

A Python wrapper for the OMDb API.

https://pypi.org/project/omdb/

> This library and its author are not endorsed by or affiliated with OMDbAPI.com.

## Installation

1. Clone the repository.

   ```bash
   git clone https://github.com/devsreject/slate.git
   cd slate/
   ```

2. Create and activate a virtual environment.

3. Install the required dependencies.

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root.

   ```text
   SECRET_KEY=your_secret_key
   OMDB_API_KEY=your_omdb_api_key
   ```

   - `SECRET_KEY` is required for Flask session management and authentication.
   - Obtain an OMDb API key from: https://www.omdbapi.com/apikey.aspx

5. Create the database.

   ```bash
   flask shell
   ```

   Then run:

   ```python
   from main import db

   db.create_all()
   ```

6. Start the application.

   ```bash
   flask run
   ```

## Screenshots

### Home

![Home Screen](screenshots/ss1.png)

### Create Watchlists

![Add/Create Watchlists](screenshots/ss2.png)

### Media Details

![Detailed View](screenshots/ss3.png)

### Watchlist

![Watchlist](screenshots/ss4.png)

## Notes

This project is intended for educational and portfolio purposes.