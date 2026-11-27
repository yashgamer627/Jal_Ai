# Free hosting setup

The repository includes a Render Blueprint for the Java API, Python ML API, dashboard and an embedded H2 database in one Docker web service. The Docker image trains the synthetic models during its build. No paid database or other hosting account is needed.

## Deploy

1. Open <https://render.com/deploy?repo=https://github.com/yashgamer627/Jal_Ai> and sign into Render.
2. Review the `jalai` web service and choose the **Free** plan if prompted.
3. Deploy. The first Docker build compiles the Java app and trains the synthetic ML models. Render shows the public service URL on the service page. That URL is the dashboard; append `/swagger-ui/index.html` for the Java API docs.

## Free-tier behavior

Render spins a free web service down after 15 minutes without traffic; waking it takes about a minute. It has a temporary filesystem and may restart free services. The hosted profile uses an in-memory database, so generated readings, alerts and other app records reset when the service sleeps or restarts. The model files are baked into the Docker image and regenerated on a new build. Free-tier limits and availability are controlled by the provider and may change.

This project is an academic prototype using synthetic sensor data. Do not connect it to real infrastructure or treat its predictions as operational advice.

