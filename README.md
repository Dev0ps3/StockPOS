# StockPOS – Inventory Management System

StockPOS is a web-based Inventory Management System developed using **Python and Django**, with **PostgreSQL** as its database management system.

The system is designed to streamline business operations by providing tools for managing products, suppliers, inventory, purchase orders, sales transactions, deliveries, and reports through a centralized platform.

## Features

- **Dashboard** – Provides an overview of inventory and business operations.
- **Product Management** – Create, view, update, and manage product records, categories, units, and pricing.
- **Supplier Management** – Maintain supplier information and records.
- **Inventory Management** – Monitor stock quantities and inventory information.
- **Point of Sale (POS)** – Process sales transactions and support cashier operations.
- **Sales Management** – Maintain sales records, discounts, and transaction information.
- **Purchase Order Management** – Create and manage purchase orders and their items.
- **Delivery Management** – Manage delivery records and track delivery details.
- **Reports** – View business and transaction reports.
- **Backup Management** – Manage database backups.
- **User Management** – Manage system users and access permissions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web application framework |
| PostgreSQL | Relational database management |
| HTML | Web page structure |
| CSS | User interface styling |
| Git | Version control |
| GitHub | Source code hosting |

## Project Structure


StockPOS/
│
├── accounts_app/          # User accounts and permissions
├── backup_app/            # Database backup management
├── dashboard_app/         # Dashboard functionality
├── inventory_app/         # Inventory management
├── product_app/           # Product management
├── purchase_order_app/    # Purchase order management
├── reports_app/           # Business reports
├── sales_app/             # Sales and POS functionality
├── supplier_app/          # Supplier management
│
├── inventory_system/      # Django project configuration
├── media/                 # Uploaded media and backup files
├── static/                # CSS, icons, and static assets
├── templates/             # HTML templates
├── manage.py               # Django management utility
└── .gitignore              # Git ignored files configuration
```

## Installation and Setup

### Prerequisites

Before running StockPOS, make sure you have installed:

- Python 3.x
- PostgreSQL
- pip (Python package manager)
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Dev0ps3/StockPOS.git
```

### 2. Navigate to the Project Directory

```bash
cd StockPOS
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Project Dependencies

Install the Python packages required by the project, including Django and the PostgreSQL database adapter configured for the application.

If a `requirements.txt` file is available, use:

```bash
pip install -r requirements.txt
```

### 6. Configure the PostgreSQL Database

1. Make sure your PostgreSQL server is running.
2. Create a PostgreSQL database for StockPOS.
3. Configure the database connection in `inventory_system/settings.py` or the environment variables used by the project.
4. Ensure the configured database credentials and database name match your PostgreSQL setup.

**Important:** Do not commit database passwords, secret keys, or other sensitive credentials to GitHub.

### 7. Apply Database Migrations

```bash
python manage.py migrate
```

### 8. Run the Development Server

```bash
python manage.py runserver
```

### 9. Access the Application

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

## Development Notes

- StockPOS follows Django's application-based architecture.
- PostgreSQL is used for relational database storage.
- The system is organized into separate Django applications for easier development and maintenance.
- Git and GitHub are used for source control and project hosting.

## Project Information

| Detail | Description |
|---|---|
| Project Name | StockPOS |
| Project Type | Web-Based Inventory Management System |
| Backend Framework | Django |
| Programming Language | Python |
| Database | PostgreSQL |
| Repository | [Dev0ps3/StockPOS](https://github.com/Dev0ps3/StockPOS) |

## License

This project is intended for educational and portfolio purposes. No formal open-source license has been specified.
