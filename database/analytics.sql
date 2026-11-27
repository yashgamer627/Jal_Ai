USE jalai_db;
-- Recent measured inlet/outlet totals by zone.
SELECT z.name, SUM(sr.inlet_flow_lpm) inlet_lpm, SUM(sr.outlet_flow_lpm) outlet_lpm FROM sensor_readings sr JOIN pipelines p ON p.id=sr.pipeline_id JOIN zones z ON z.id=p.zone_id WHERE sr.recorded_at >= NOW()-INTERVAL 24 HOUR GROUP BY z.id,z.name;
-- Open alerts by severity.
SELECT severity, COUNT(*) alert_count FROM alerts WHERE status='OPEN' GROUP BY severity;
-- Persisted positive predictions by pipeline.
SELECT p.code, COUNT(*) positive_predictions FROM predictions pr JOIN sensor_readings sr ON sr.id=pr.reading_id JOIN pipelines p ON p.id=sr.pipeline_id WHERE pr.predicted_class=1 GROUP BY p.code ORDER BY positive_predictions DESC;
