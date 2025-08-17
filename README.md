# Expense Tracker Project

This is a Django project for tracking expenses with a user-friendly registration and login system. After successful login, users are redirected to a dashboard page where they can manage their expenses.

## Project Structure

```
expense_tracker
├── expense_tracker
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   └── templates
│       └── accounts
│           ├── login.html
│           ├── register.html
│           └── dashboard.html
├── manage.py
├── requirements.txt
└── README.md
```

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone <repository-url>
   cd expense_tracker
   ```

2. **Create a virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install the required packages:**
   ```
   pip install -r requirements.txt
   ```

4. **Set up the PostgreSQL database:**
   - Create a PostgreSQL database named `crud_db`.
   - Update the database settings in `expense_tracker/settings.py` if necessary.

5. **Run migrations:**
   ```
   python manage.py migrate
   ```

6. **Create a superuser (optional):**
   ```
   python manage.py createsuperuser
   ```

7. **Run the development server:**
   ```
   python manage.py runserver
   ```

8. **Access the application:**
   Open your web browser and go to `http://127.0.0.1:8000/`.

## Features

- User registration and login system
- Dashboard for managing expenses
- Responsive and visually appealing templates

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.