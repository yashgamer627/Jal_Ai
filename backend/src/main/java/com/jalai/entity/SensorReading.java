package com.jalai.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity @Table(name="sensor_readings",indexes=@Index(name="idx_reading_pipeline_time",columnList="pipeline_id,recorded_at")) public class SensorReading {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @ManyToOne(optional=false) @JoinColumn(name="pipeline_id") private Pipeline pipeline;
 private double pressureBar,inletFlowLpm,outletFlowLpm,consumptionLiters,temperatureCelsius,historicalPressureBar,historicalFlowLpm;
 @Column(nullable=false) private boolean simulated=true;
 @Column(name="recorded_at",nullable=false) private Instant recordedAt=Instant.now();
 public SensorReading(){} public Long getId(){return id;} public Pipeline getPipeline(){return pipeline;} public void setPipeline(Pipeline v){pipeline=v;} public double getPressureBar(){return pressureBar;} public void setPressureBar(double v){pressureBar=v;} public double getInletFlowLpm(){return inletFlowLpm;} public void setInletFlowLpm(double v){inletFlowLpm=v;} public double getOutletFlowLpm(){return outletFlowLpm;} public void setOutletFlowLpm(double v){outletFlowLpm=v;} public double getConsumptionLiters(){return consumptionLiters;} public void setConsumptionLiters(double v){consumptionLiters=v;} public double getTemperatureCelsius(){return temperatureCelsius;} public void setTemperatureCelsius(double v){temperatureCelsius=v;} public double getHistoricalPressureBar(){return historicalPressureBar;} public void setHistoricalPressureBar(double v){historicalPressureBar=v;} public double getHistoricalFlowLpm(){return historicalFlowLpm;} public void setHistoricalFlowLpm(double v){historicalFlowLpm=v;} public boolean isSimulated(){return simulated;} public void setSimulated(boolean v){simulated=v;} public Instant getRecordedAt(){return recordedAt;} public void setRecordedAt(Instant v){recordedAt=v;}
}
