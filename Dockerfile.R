# Entorno de R para src/modelo/modelo.R (servicio `modelo` de docker-compose.yml).
# R fijado por la imagen; paquetes fijados en paquetes.R. Sin credenciales: solo lee DATOS_DIR (/datos).
FROM rocker/r-ver:4.3.1

# cmake: nloptr (dependencia de lme4) compila nlopt desde fuentes
RUN apt-get update && apt-get install -y --no-install-recommends cmake && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY paquetes.R config.toml ./
COPY src/modelo/instalar.R src/modelo/
RUN Rscript src/modelo/instalar.R

COPY src/modelo ./src/modelo
CMD ["Rscript", "src/modelo/modelo.R"]
