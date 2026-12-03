# Electronics Sales Analytics

A Flask + MySQL web application for viewing electronics sales, products, inventory, suppliers, customers, offers, payments analytics, and reports.

## Tech stack

- Python / Flask
- MySQL 8.0+
- HTML, CSS, JavaScript

## Project structure

```text
Electronics_Sales_Analytics/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── My Sql/
│   ├── electronics_sales.sql        # Complete database setup + sample business data
│   └── electronics_sales_*.sql      # Individual table exports
├── templates/
└── static/css/
```

## Setup (Windows PowerShell)

1. Install Python 3.10+ and MySQL 8.0+. Start the MySQL server.
2. Open this project folder in a terminal.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and set a unique `FLASK_SECRET_KEY`, your MySQL credentials, and strong admin credentials. Do not commit `.env`.
6. Import the database in MySQL Workbench or run:

   ```powershell
   mysql -u root -p < "My Sql/electronics_sales.sql"
   ```

7. Start the application:

   ```powershell
   python app.py
   ```

8. Open http://127.0.0.1:5000/ and register a user account. Admin login is at `/admin` and uses the `ADMIN_USERNAME` / `ADMIN_PASSWORD` values from `.env`.

## Database notes

- `My Sql/electronics_sales.sql` creates the `electronics_sales` database and its tables in dependency-safe order.
- The SQL file includes example business records, but intentionally does not include pre-created user accounts or passwords. Register a fresh account in the application.
- Import the master SQL file once into a new/empty project database. It contains `DROP TABLE` statements for the project tables.

## Security notes

- Keep `.env` private. Never commit database passwords, Flask secret keys, or admin credentials.
- User passwords created through registration are stored as password hashes.
- Self-service password reset is intentionally disabled until a verified email reset flow is configured.
- The Payments page is an analytics view of sales totals; it does not process real payments.

## Known scope

This repository packages the supplied project and fixes the identified setup, naming, credential, and supplier-form routing issues. A live end-to-end test still requires a configured MySQL server and the `.env` values on your machine.
