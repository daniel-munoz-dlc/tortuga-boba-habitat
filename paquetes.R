# Versiones de R y paquetes con las que se generó docs/informes/modelo.md. Las leen instalar.R (para instalarlas) y
# modelo.R (para avisar en el informe si las instaladas no coinciden).
R_VERSION <- "4.3.1"
PAQUETES <- c(
  # orden de instalación: dependencias primero
  Rcpp = "1.0.13", RcppEigen = "0.3.4.0.2", Matrix = "1.6-5", nlme = "3.1-162", mgcv = "1.8-42",
  numDeriv = "2016.8-1.1", minqa = "1.2.8", nloptr = "2.1.1", MASS = "7.3-60", lattice = "0.21-8",
  boot = "1.3-28.1", lme4 = "1.1-35.5", rbibutils = "2.3", Rdpack = "2.6.3", reformulas = "0.4.0",
  TMB = "1.9.17", glmmTMB = "1.1.11", survival = "3.5-5", data.table = "1.16.0"
)
