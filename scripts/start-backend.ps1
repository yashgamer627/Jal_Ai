$ErrorActionPreference='Stop'; $root=Split-Path -Parent $PSScriptRoot; Set-Location "$root/backend"
if ((java -version 2>&1 | Out-String) -notmatch '17\.') { throw 'Java 17 is required. Set JAVA_HOME/PATH to a JDK 17 installation.' }
mvn spring-boot:run
