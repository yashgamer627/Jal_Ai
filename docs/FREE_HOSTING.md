# Free hosting setup

The repository includes a Render Blueprint for the Java API, Python ML API and dashboard in one Docker web service. It trains the synthetic models while building the image. The database stays on Aiven's free MySQL service.

## 1. Create the free MySQL database

1. Create an Aiven account at <https://console.aiven.io/signup> and create a **MySQL** service on its free plan.
2. In the service's Query editor, run `database/schema.sql` from this repository. `database/seed.sql` is optional because Spring seeds the initial zones and pipelines.
3. Copy the service host, port, database user, and password. Use the database name `jalai_db`.

## 2. Deploy the app on Render

1. Open <https://render.com/deploy?repo=https://github.com/yashgamer627/Jal_Ai> and sign into Render.
2. Render reads `render.yaml` and builds the Docker service. When prompted for environment values, set:
   - `DB_URL`: `jdbc:mysql://<AIVEN_HOST>:<AIVEN_PORT>/jalai_db?sslMode=REQUIRED&serverTimezone=UTC`
   - `DB_USER`: the Aiven database user
   - `DB_PASSWORD`: the Aiven database password
3. Wait for the first Docker build and deployment. Render shows the public service URL on the service page. That URL is the dashboard; append `/swagger-ui/index.html` for the Java API docs.

## Free-tier behavior

Render's free web service sleeps after 15 minutes without traffic and may take about a minute to wake. Its local filesystem is temporary, so application records are kept in MySQL. The model files are baked into each Docker image and regenerated on a new build. Free-tier limits and availability are controlled by the providers and may change.

This project is an academic prototype using synthetic sensor data. Do not connect it to real infrastructure or treat its predictions as operational advice.
