package com.jalai.config;
import com.jalai.entity.*; import com.jalai.repository.*; import org.springframework.boot.CommandLineRunner; import org.springframework.context.annotation.Bean; import org.springframework.context.annotation.Configuration;
@Configuration public class SeedData {
 @Bean CommandLineRunner seed(ZoneRepository zones,PipelineRepository pipes){return args->{if(zones.count()>0)return; for(int z=1;z<=5;z++){Zone zone=zones.save(new Zone(String.format("Z%02d",z),"Distribution Zone "+z,"Municipal Sector "+z)); for(int p=1;p<=4;p++)pipes.save(new Pipeline(String.format("P%02d",(z-1)*4+p),"Pipeline "+((z-1)*4+p),zone,5+(z-1)*7+p*2));}};}
}
