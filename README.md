The Student Re-Registration Portal is a web-based application designed to support the school's annual student re-registration process. It provides parents with an online form to submit re-registration information for one or more children and a reference-based page to check an application’s status. School staff use a protected administration portal to review applications, update their status, record remarks, view status history and access registration reports.
1. Locate the .env.example file in the project root.
Create a copy and rename it to: .env

2. Open .env and configure the values:
SECRET_KEY=replace-with-your-own-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=student_registration_db
DB_USER=abs_user
DB_PASSWORD=change-this-password
DB_HOST=db
DB_PORT=5432

3. Replace the placeholder secret key and database password with your own values.

4. Open Docker Desktop and make sure the Docker Engine is running.
From the project directory, execute:
docker compose up --build -d

5. Run Database Migrations
Run:
docker compose exec web python manage.py migrate

6. Create an Administrator Account
Run:
docker compose exec web python manage.py createsuperuser
Enter the requested username, email address, and password.
This account will be used to access the Django administration interface.

7. Access the Application

Once the containers are running, open:

Application: http://localhost:8000/

Or you can also test it using - https://student-re-registration.onrender.com
