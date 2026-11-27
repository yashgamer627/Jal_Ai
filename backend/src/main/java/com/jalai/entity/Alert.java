package com.jalai.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity @Table(name="alerts") public class Alert {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @ManyToOne(optional=false) @JoinColumn(name="pipeline_id") private Pipeline pipeline;
 @Column(nullable=false) private String type,severity,description,recommendedAction;
 @Column(nullable=false) private String status="OPEN";
 @Column(nullable=false) private Instant createdAt=Instant.now();
 public Alert(){} public Long getId(){return id;} public Pipeline getPipeline(){return pipeline;} public void setPipeline(Pipeline v){pipeline=v;} public String getType(){return type;} public void setType(String v){type=v;} public String getSeverity(){return severity;} public void setSeverity(String v){severity=v;} public String getDescription(){return description;} public void setDescription(String v){description=v;} public String getRecommendedAction(){return recommendedAction;} public void setRecommendedAction(String v){recommendedAction=v;} public String getStatus(){return status;} public void setStatus(String v){status=v;} public Instant getCreatedAt(){return createdAt;}
}
