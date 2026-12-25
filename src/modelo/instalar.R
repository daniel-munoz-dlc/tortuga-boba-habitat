# Instala las versiones fijadas en paquetes.R (solo las que falten o no coincidan), desde las fuentes archivadas de
# CRAN con remotes::install_version. Lo usa Dockerfile.R. En Windows, compilar desde fuentes necesita Rtools; en
# local se instalaron los binarios de CRAN de esas mismas versiones.
#
# Uso (desde la raíz del repositorio): Rscript src/modelo/instalar.R
# CRAN_REPO cambia el repositorio (por defecto, cloud.r-project.org).

dir_script <- dirname(normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))))
source(file.path(dirname(dirname(dir_script)), "paquetes.R"))
repos <- Sys.getenv("CRAN_REPO", "https://cloud.r-project.org")
v_r <- paste(R.version$major, R.version$minor, sep = ".")
if (v_r != R_VERSION) warning(sprintf("R %s instalado; paquetes.R fija R %s", v_r, R_VERSION))
instalada <- function(p) if (requireNamespace(p, quietly = TRUE)) packageDescription(p)$Version else NA_character_
distintas <- function() names(PAQUETES)[!mapply(function(p, v) identical(instalada(p), v), names(PAQUETES), PAQUETES)]
pendientes <- distintas()
if (length(pendientes) && !requireNamespace("remotes", quietly = TRUE)) install.packages("remotes", repos = repos)
for (p in pendientes) {  # en el orden de paquetes.R: dependencias primero
  message(sprintf("instalando %s %s", p, PAQUETES[[p]]))
  remotes::install_version(p, version = PAQUETES[[p]], repos = repos, upgrade = "never", dependencies = FALSE)
}
falla <- distintas()
if (length(falla)) stop("no coinciden: ", paste(falla, collapse = ", "))
message("paquetes de R como en paquetes.R")
