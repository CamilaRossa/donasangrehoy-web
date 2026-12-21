# DonaSangreHOY

Web platform that connects blood donation requests with compatible donors in Rafaela, Argentina, and nearby towns.

When a request is published, the system finds registered donors with a compatible blood type and notifies them by email. I built it as the final project for my Computer Engineering degree. The interface is in Spanish.

## Screenshots
| Home | Donation request | Statistics panel |
|---|---|---|
| ![Home page](docs/screenshots/home.png) | ![Donation request](docs/screenshots/request.png) | ![Statistics panel](docs/screenshots/statistics.png) |

<details>
<summary>More screenshots</summary>

![Home page, second view](docs/screenshots/home-2.png)
![Donation request, second view](docs/screenshots/request-2.png)
![Statistics panel, second view](docs/screenshots/statistics-2.png)

</details>

## Features

- Publish, edit and close blood donation requests
- Email notifications to compatible donors
- Reminders for past donors through a management command
- Sign-up and login with email or Google
- Statistics panel for staff
- Admin panel to manage site content and donation centers

## Tech stack

- **Backend:** Python 3.11, Django 5.2
- **Database:** PostgreSQL in production, SQLite in development
- **Authentication:** django-allauth (Google OAuth)
- **Email:** SendGrid
- **Static files:** WhiteNoise

## Technical decisions

### Blood type compatibility

TODO

### Avoiding duplicate notifications

TODO

### Changing the scope because of regulation

TODO

## Run it locally

```bash
git clone https://github.com/CamilaRossa/donasangrehoy-web.git
cd donasangrehoy-web
python -m venv .venv
```

Activate the virtual environment:

```bash
.\.venv\Scripts\Activate.ps1   # Windows (PowerShell)
source .venv/bin/activate      # macOS / Linux
```

Install the dependencies and copy `.env.example` to a new file named `.env`:

```bash
pip install -r requirements.txt
cp .env.example .env
```

Set your own `SECRET_KEY` in `.env`, then run:

```bash
python manage.py migrate
python manage.py loaddata contenido.json
python manage.py createsuperuser
python manage.py runserver
```

The site will be available at `http://127.0.0.1:8000`.

Emails are only sent if `SENDGRID_API_KEY` and `EMAIL_FROM` are set. Google login requires your own OAuth credentials.

## Tests

```bash
python manage.py collectstatic --noinput
python manage.py test
```

SendGrid is mocked, so the tests never send real emails.

## Project structure

```text
busquedas/   donation requests, notifications, statistics and site content
usuarios/    custom user model, profiles and donor reminders
config/      settings and URLs
templates/   HTML templates
static/      icons
```

## Author

Camila Rossa · [LinkedIn](https://www.linkedin.com/in/camilarossa/) · [GitHub](https://github.com/CamilaRossa)
