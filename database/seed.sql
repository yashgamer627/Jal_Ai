USE jalai_db;
INSERT IGNORE INTO zones(code,name,district) VALUES
('Z01','Distribution Zone 1','Municipal Sector 1'),('Z02','Distribution Zone 2','Municipal Sector 2'),
('Z03','Distribution Zone 3','Municipal Sector 3'),('Z04','Distribution Zone 4','Municipal Sector 4'),
('Z05','Distribution Zone 5','Municipal Sector 5');
-- Keep these IDs stable by seeding zones before pipelines in a fresh database.
INSERT IGNORE INTO pipelines(code,name,zone_id,age_years,status) VALUES
('P01','Pipeline 1',(SELECT id FROM zones WHERE code='Z01'),7,'MONITORED'),('P02','Pipeline 2',(SELECT id FROM zones WHERE code='Z01'),9,'MONITORED'),('P03','Pipeline 3',(SELECT id FROM zones WHERE code='Z01'),11,'MONITORED'),('P04','Pipeline 4',(SELECT id FROM zones WHERE code='Z01'),13,'MONITORED'),
('P05','Pipeline 5',(SELECT id FROM zones WHERE code='Z02'),14,'MONITORED'),('P06','Pipeline 6',(SELECT id FROM zones WHERE code='Z02'),16,'MONITORED'),('P07','Pipeline 7',(SELECT id FROM zones WHERE code='Z02'),18,'MONITORED'),('P08','Pipeline 8',(SELECT id FROM zones WHERE code='Z02'),20,'MONITORED'),
('P09','Pipeline 9',(SELECT id FROM zones WHERE code='Z03'),21,'MONITORED'),('P10','Pipeline 10',(SELECT id FROM zones WHERE code='Z03'),23,'MONITORED'),('P11','Pipeline 11',(SELECT id FROM zones WHERE code='Z03'),25,'MONITORED'),('P12','Pipeline 12',(SELECT id FROM zones WHERE code='Z03'),27,'MONITORED'),
('P13','Pipeline 13',(SELECT id FROM zones WHERE code='Z04'),28,'MONITORED'),('P14','Pipeline 14',(SELECT id FROM zones WHERE code='Z04'),30,'MONITORED'),('P15','Pipeline 15',(SELECT id FROM zones WHERE code='Z04'),32,'MONITORED'),('P16','Pipeline 16',(SELECT id FROM zones WHERE code='Z04'),34,'MONITORED'),
('P17','Pipeline 17',(SELECT id FROM zones WHERE code='Z05'),35,'MONITORED'),('P18','Pipeline 18',(SELECT id FROM zones WHERE code='Z05'),37,'MONITORED'),('P19','Pipeline 19',(SELECT id FROM zones WHERE code='Z05'),39,'MONITORED'),('P20','Pipeline 20',(SELECT id FROM zones WHERE code='Z05'),41,'MONITORED');
