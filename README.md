# Order Manager

A local order management application designed for small clothing stores.

## Features

- Create, edit, and delete customer orders
- Search orders by order number
- Track order status
- Daily and monthly sales reports
- USD currency support
- Persistent SQLite database
- Responsive, mobile-friendly dashboard

## Technology

- Python 3
- Flask
- SQLite
- HTML and CSS

## Requirements

- Python 3.10 or newer
- Flask

## Installation

1. Install Python.
2. Open a terminal in the project folder.
3. Install dependencies:

   pip install -r requirements.txt

## Run the Application

Run this command from the project folder:

python -c "from app import app; app.run(host='127.0.0.1', port=5001, debug=False)"

Then open this address in your browser:

http://127.0.0.1:5001

## Database

The application uses a local SQLite database named orders.db.
Order data is stored locally and remains available after restarting the application.

## Project Structure

- app.py - Flask application and user interface
- database.py - Database operations
- requirements.txt - Python dependencies
- README.md - Project documentation
- orders.db - Local database created or used by the application

## Notes

This is a local web application intended for use on one computer.
It runs in a web browser and is not currently packaged as a standalone Windows executable.
