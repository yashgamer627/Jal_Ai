package com.jalai.entity;
import jakarta.persistence.*;
@Entity @Table(name="zones") public class Zone {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) private Long id;
 @Column(nullable=false,unique=true,length=40) private String code;
 @Column(nullable=false) private String name;
 private String district;
 public Zone() {} public Zone(String code,String name,String district){this.code=code;this.name=name;this.district=district;}
 public Long getId(){return id;} public String getCode(){return code;} public void setCode(String v){code=v;} public String getName(){return name;} public void setName(String v){name=v;} public String getDistrict(){return district;} public void setDistrict(String v){district=v;}
}
