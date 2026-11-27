package com.jalai.entity;
import jakarta.persistence.*;
@Entity @Table(name="pipelines") public class Pipeline {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @Column(nullable=false,unique=true,length=40) private String code;
 @Column(nullable=false) private String name;
 @ManyToOne(optional=false) @JoinColumn(name="zone_id") private Zone zone;
 @Column(nullable=false) private double ageYears;
 @Column(nullable=false) private String status="MONITORED";
 public Pipeline() {} public Pipeline(String code,String name,Zone zone,double ageYears){this.code=code;this.name=name;this.zone=zone;this.ageYears=ageYears;}
 public Long getId(){return id;} public String getCode(){return code;} public void setCode(String v){code=v;} public String getName(){return name;} public void setName(String v){name=v;} public Zone getZone(){return zone;} public void setZone(Zone v){zone=v;} public double getAgeYears(){return ageYears;} public void setAgeYears(double v){ageYears=v;} public String getStatus(){return status;} public void setStatus(String v){status=v;}
}
