package com.jalai.entity;
import jakarta.persistence.*; import java.time.*;
@Entity @Table(name="demand_forecasts",uniqueConstraints=@UniqueConstraint(columnNames={"zone_id","forecast_date"})) public class DemandForecast {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @ManyToOne(optional=false) @JoinColumn(name="zone_id") private Zone zone;
 @Column(name="forecast_date",nullable=false) private LocalDate forecastDate;
 @Column(nullable=false) private double demandLiters;
 private String modelVersion;
 @Column(nullable=false) private Instant createdAt=Instant.now();
 public DemandForecast(){} public Long getId(){return id;} public Zone getZone(){return zone;} public void setZone(Zone v){zone=v;} public LocalDate getForecastDate(){return forecastDate;} public void setForecastDate(LocalDate v){forecastDate=v;} public double getDemandLiters(){return demandLiters;} public void setDemandLiters(double v){demandLiters=v;} public String getModelVersion(){return modelVersion;} public void setModelVersion(String v){modelVersion=v;}
}
