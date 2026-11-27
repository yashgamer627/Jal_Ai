package com.jalai.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity @Table(name="predictions") public class Prediction {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @ManyToOne(optional=false) @JoinColumn(name="reading_id") private SensorReading reading;
 private int predictedClass; private double probability,riskScore; private String riskCategory,modelName,kind;
 @Column(nullable=false) private Instant createdAt=Instant.now();
 public Prediction(){} public Long getId(){return id;} public SensorReading getReading(){return reading;} public void setReading(SensorReading v){reading=v;} public int getPredictedClass(){return predictedClass;} public void setPredictedClass(int v){predictedClass=v;} public double getProbability(){return probability;} public void setProbability(double v){probability=v;} public double getRiskScore(){return riskScore;} public void setRiskScore(double v){riskScore=v;} public String getRiskCategory(){return riskCategory;} public void setRiskCategory(String v){riskCategory=v;} public String getModelName(){return modelName;} public void setModelName(String v){modelName=v;} public String getKind(){return kind;} public void setKind(String v){kind=v;} public Instant getCreatedAt(){return createdAt;}
}
