
# Rental Housing API

A REST API for a housing rental platform developed with Django and Django REST Framework.

## Project Description

The application allows tenants to search for rental properties, make bookings and leave reviews. Landlords can manage their property listings and booking requests.

## Technologies

- Python 3.14
- Django 6.1
- Django REST Framework
- MySQL
- JWT Authentication
- django-filter
- Docker
- Docker Compose

## Main Features

- User registration and login
- JWT authentication
- Tenant and landlord roles
- Create, update and delete property listings
- Search properties by title and description
- Filter by city, district, price, number of rooms and property type
- Sort properties by price and creation date
- Create and manage bookings
- Confirm, reject and cancel bookings
- Leave reviews after completed rentals
- Search history
- Popular search queries
- Popular properties based on views

## Project Structure

- `accounts/` - user registration, profiles and authentication
- `properties/` - property listings
- `bookings/` - rental bookings
- `reviews/` - property reviews
- `search_history/` - search history and popular searches
- `config/` - Django project configuration

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/andreystorchevoi-cpu/FinalProject.git
   cd FinalProject
   ```

2. Create and activate a virtual environment.

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file with your database credentials and Django secret key.

5. Apply migrations:

   ```bash
   python manage.py migrate
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

## Docker

Build and start the application:

```bash
docker compose up --build
```

The API will be available at:

http://127.0.0.1:8000/

Stop the application with:

```bash
docker compose down
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `/api/accounts/register/` | User registration |
| `/api/accounts/login/` | User login |
| `/api/accounts/token/refresh/` | Refresh JWT token |
| `/api/properties/` | List and create properties |
| `/api/properties/<id>/` | Retrieve, update or delete a property |
| `/api/properties/popular/` | Popular properties |
| `/api/bookings/` | List and create bookings |
| `/api/bookings/<id>/status/` | Update booking status |
| `/api/bookings/<id>/cancel/` | Cancel a booking |
| `/api/reviews/` | List and create reviews |
| `/api/search-history/` | User search history |
| `/api/search-history/popular/` | Popular search queries |

## Testing

Run all automated tests:

```bash
python manage.py test
```

## Author

Final Django Project - Rental Housing API
