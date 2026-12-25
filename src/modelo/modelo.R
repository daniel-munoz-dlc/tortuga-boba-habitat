# Modelo principal de selección de hábitat (usado frente a disponible): juveniles, escenario P5t_sp, fondo p95_n10.
#
# - Modelo principal: log10 chl (a) + log10 profundidad. Referencia: solo log10 chl (a), en las mismas filas.
# - Método de Muff, Signer y Fieberg 2020 (doi:10.1111/1365-2656.13087): logística condicional ajustada como Poisson con un intercepto
#   por estrato (animal-día) de varianza fija grande y pendientes aleatorias por animal, independientes entre sí.
# - Contraste en dos pasos: un clogit por animal (survival::clogit) y combinación de los coeficientes por efectos
#   aleatorios (DerSimonian-Laird; supuesto del autor, ver informe).
# - Intervalos por bootstrap remuestreando animales enteros (percentiles). Sin p-valores.
#
# Entrada: DATOS_DIR/processed/modelos/datos_modelo.csv (de `python -m src.modelo.preparar`).
# Salidas: docs/informes/modelo.md y DATOS_DIR/processed/modelos/ (coeficientes, bootstrap y clogit por animal en CSV).
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/modelo.R            # B = 1000 réplicas
#   Rscript src/modelo/modelo.R --B 50     # prueba rápida
# DATOS_DIR sale de la variable de entorno o, si no está, solo de la línea DATOS_DIR del .env de la raíz.

suppressPackageStartupMessages({
  library(data.table)
  library(glmmTMB)
  library(survival)
  library(parallel)
})

SEMILLA <- 20261008L  # la de src/clorofila/clorofila.py
ESCENARIO <- "P5t_sp"
CONJUNTO <- "p95_n10"
GRUPO <- "juveniles"
LOG_SD_ESTRATO <- log(1e3)  # varianza fija 10^6 del intercepto por estrato (Muff et al. 2020)
MIN_ESTRATOS_CLOGIT <- 20  # supuesto del autor: animales con menos animal-días no entran en el paso 1
NOMBRES <- c(chl = "log10 chl (a)", lprof = "log10 profundidad")
MODELOS <- list(principal = c("chl", "lprof"), referencia = c("chl"))

args <- commandArgs(trailingOnly = TRUE)
B <- if ("--B" %in% args) as.integer(args[which(args == "--B") + 1]) else 1000L

# ------------------------------------------------------------------ rutas
dir_script <- dirname(normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))))
RAIZ <- dirname(dirname(dir_script))  # raíz del repositorio (src/modelo/ -> ../..)
# Salidas: [rutas] de config.toml, bajo SALIDAS_DIR si está definida (igual que src/comun/rutas.py).
dir_salida <- function(clave) {
  l <- grep(sprintf("^\\s*%s\\s*=", clave), readLines(file.path(RAIZ, "config.toml"), warn = FALSE), value = TRUE)
  base <- Sys.getenv("SALIDAS_DIR")
  ruta <- file.path(if (base == "") RAIZ else base, sub("^[^=]*=\\s*\"([^\"]*)\".*$", "\\1", l[1]))
  dir.create(ruta, recursive = TRUE, showWarnings = FALSE)
  ruta
}
INFORME <- file.path(dir_salida("informes"), "modelo.md")
source(file.path(RAIZ, "paquetes.R"))

dir_datos <- function() {
  d <- Sys.getenv("DATOS_DIR")
  env <- file.path(RAIZ, ".env")
  if (d == "" && file.exists(env)) {  # solo la clave DATOS_DIR, como cargar_env() de Python
    l <- grep("^\\s*DATOS_DIR\\s*=", readLines(env, warn = FALSE), value = TRUE)
    if (length(l)) d <- gsub("^[\"']|[\"']$", "", trimws(sub("^[^=]*=", "", l[1])))
  }
  if (d == "") d <- "data"
  if (grepl("^([A-Za-z]:)?[/\\\\]", d)) d else file.path(RAIZ, d)
}

# ------------------------------------------------------------------ datos
leer_datos <- function() {
  fread(file.path(dir_datos(), "processed", "modelos", "datos_modelo.csv"),
        colClasses = list(character = c("conjunto_fondo", "clase")), na.strings = c("NA", ""))
}

# Los argumentos solo los cambia src/modelo/sensibilidades.R; por defecto, el modelo principal.
# - col_chl / col_prof: columnas que entran (en log10) como `chl` y `lprof`. Siempre se exige chl_a y prof_m
#   no NaN, para que todas las variantes usen las mismas celdas.
# - esc: estandarización fija (la del principal); la variable que falte se estandariza con estas filas.
cargar <- function(todo = leer_datos(), escenario = ESCENARIO, conjunto = CONJUNTO, grupo = GRUPO,
                   col_chl = "chl_a", col_prof = "prof_m", esc = NULL) {
  e_ <- escenario; g_ <- grupo; c_ <- conjunto  # mismos nombres que las columnas
  d <- todo[escenario == e_ & grupo == g_ & (uso == 1 | conjunto_fondo == c_)]
  n0 <- list(animales = uniqueN(d$animal), estratos = uniqueN(d$estrato), fondo = sum(d$uso == 0))
  d[, `:=`(chl = log10(get(col_chl)), lprof = log10(get(col_prof)))]
  sin_dato <- d[uso == 1 & (is.na(chl) | is.na(lprof) | is.na(chl_a) | is.na(prof_m))]
  d <- d[!is.na(chl) & !is.na(lprof) & !is.na(chl_a) & !is.na(prof_m)]
  # estratos completos: con su presencia y al menos un punto de fondo
  ok <- d[, .(p = sum(uso == 1), f = sum(uso == 0)), by = estrato][p == 1 & f >= 1, estrato]
  d <- d[estrato %in% ok]
  for (v in setdiff(c("chl", "lprof"), names(esc))) esc[[v]] <- c(mean(d[[v]]), sd(d[[v]]))
  for (v in names(esc)) set(d, j = v, value = (d[[v]] - esc[[v]][1]) / esc[[v]][2])
  list(d = d[, .(animal, estrato, uso, clase, chl, lprof)], n0 = n0, sin_dato = sin_dato, esc = esc)
}

# ---------------------------------------------------------------- modelos
formula_muff <- function(vars) {
  as.formula(paste("uso ~ -1 +", paste(vars, collapse = " + "), "+ (1 | estrato) +",
                   paste0("(0 + ", vars, " | animal)", collapse = " + ")))
}

ajustar_muff <- function(d, vars) {
  # theta: (1 | estrato) va primero y se fija; las pendientes por animal se estiman
  m <- tryCatch(suppressWarnings(glmmTMB(
    formula_muff(vars), family = poisson, data = d,
    map = list(theta = factor(c(NA, seq_along(vars)))),
    start = list(theta = c(LOG_SD_ESTRATO, rep(0, length(vars)))))), error = function(e) NULL)
  if (is.null(m)) return(list(ok = FALSE))
  vc <- VarCorr(m)$cond
  sds <- unlist(lapply(vc[names(vc) != "estrato"], function(x) attr(x, "stddev")))  # nombres: animal.chl, animal.1.lprof
  names(sds) <- sub("^.*\\.", "", names(sds))
  list(ok = m$fit$convergence == 0 && isTRUE(m$sdr$pdHess), beta = fixef(m)$cond[vars], sd = sds[vars],
       modelo = m)
}

clogit_animal <- function(d, vars) {
  f <- as.formula(paste("uso ~", paste(vars, collapse = " + "), "+ strata(estrato)"))
  r <- lapply(split(d, d$animal), function(x) {
    if (uniqueN(x$estrato) < MIN_ESTRATOS_CLOGIT) return(NULL)
    m <- tryCatch(suppressWarnings(clogit(f, data = x)), error = function(e) NULL)
    if (is.null(m)) return(NULL)
    data.table(animal = x$animal[1], estratos = uniqueN(x$estrato), var = vars, beta = unname(coef(m)[vars]),
               se = unname(sqrt(diag(vcov(m)))[seq_along(vars)]))
  })
  rbindlist(r)
}

dos_pasos <- function(pa) {
  # efectos aleatorios de DerSimonian-Laird por coeficiente: media ponderada y desviación entre animales (tau)
  pa[is.finite(beta) & is.finite(se) & se > 0, {
    w <- 1 / se^2
    fe <- sum(w * beta) / sum(w)
    q <- sum(w * (beta - fe)^2)
    tau2 <- max(0, (q - (.N - 1)) / (sum(w) - sum(w^2) / sum(w)))
    ws <- 1 / (se^2 + tau2)
    .(beta = sum(ws * beta) / sum(ws), tau = sqrt(tau2), animales = .N)
  }, by = var]
}

ajustar_todo <- function(d) {
  out <- list()
  for (nm in names(MODELOS)) {
    vars <- MODELOS[[nm]]
    mu <- ajustar_muff(d, vars)
    dp <- dos_pasos(clogit_animal(d, vars))
    out[[nm]] <- list(ok = mu$ok, beta = if (mu$ok) mu$beta else setNames(rep(NA, length(vars)), vars),
                      sd = if (mu$ok) mu$sd else setNames(rep(NA, length(vars)), vars),
                      dp_beta = setNames(dp$beta, dp$var)[vars], dp_tau = setNames(dp$tau, dp$var)[vars])
  }
  out
}

# -------------------------------------------------------------- bootstrap
remuestra <- function(d, animales) {
  # cada animal sorteado entra con un id nuevo (y estratos nuevos), aunque salga repetido
  rbindlist(lapply(seq_along(animales), function(k) {
    x <- d[animal == animales[k]]
    x[, `:=`(animal = paste0(animal, "#", k), estrato = paste0(estrato, "#", k))]
  }))
}

bootstrap <- function(d, B) {
  set.seed(SEMILLA)
  ids <- unique(d$animal)
  sorteos <- lapply(seq_len(B), function(b) sample(ids, length(ids), replace = TRUE))  # en el proceso principal
  una <- function(animales) {
    r <- ajustar_todo(remuestra(d, animales))
    unlist(lapply(names(r), function(nm) {
      x <- r[[nm]]
      c(setNames(as.numeric(x$ok), paste0(nm, ".ok")), setNames(x$beta, paste0(nm, ".beta.", names(x$beta))),
        setNames(x$sd, paste0(nm, ".sd.", names(x$sd))), setNames(x$dp_beta, paste0(nm, ".dpbeta.", names(x$dp_beta))),
        setNames(x$dp_tau, paste0(nm, ".dptau.", names(x$dp_tau))))
    }))
  }
  nucleos <- max(1L, min(detectCores() - 2L, 10L))
  cl <- makeCluster(nucleos)
  on.exit(stopCluster(cl))
  clusterEvalQ(cl, suppressPackageStartupMessages({library(data.table); library(glmmTMB); library(survival)}))
  clusterExport(cl, c("d", "ajustar_todo", "ajustar_muff", "formula_muff", "clogit_animal", "dos_pasos", "remuestra",
                      "MODELOS", "LOG_SD_ESTRATO", "MIN_ESTRATOS_CLOGIT"), envir = environment())
  t0 <- Sys.time()
  r <- parLapplyLB(cl, sorteos, una)
  message(sprintf("bootstrap: %d réplicas en %.1f min con %d núcleos", B, as.numeric(difftime(Sys.time(), t0, units = "mins")), nucleos))
  res <- as.data.table(do.call(rbind, r))
  res[, `:=`(replica = seq_len(.N), distintos = sapply(sorteos, uniqueN))]
  res
}

# ---------------------------------------------------------------- informe
num <- function(x, d = 2) ifelse(is.na(x), "—", formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = "."))
ent <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
ic <- function(x, d = 2) {
  x <- x[is.finite(x)]
  if (length(x) < 10) return("—")
  q <- quantile(x, c(0.025, 0.975), names = FALSE)
  sprintf("[%s; %s]", num(q[1], d), num(q[2], d))
}
tabla <- function(cab, filas, alin = NULL) {
  if (is.null(alin)) alin <- c("---", rep("---:", length(cab) - 1))
  c(paste0("| ", paste(cab, collapse = " | "), " |"), paste0("|", paste(alin, collapse = "|"), "|"),
    sapply(filas, function(f) paste0("| ", paste(f, collapse = " | "), " |")))
}

escribir_informe <- function(ctx) {
  d <- ctx$d; est <- ctx$est; bt <- ctx$bt; pa <- ctx$pa; n0 <- ctx$n0
  okp <- bt$principal.ok == 1; okr <- bt$referencia.ok == 1
  dias <- d[uso == 1, .N, by = animal][order(-N)]
  L <- c("# Modelo de selección de hábitat: juveniles", "",
         "Generado por `src/modelo/modelo.R` a partir de `src/modelo/preparar.py`. **No se edita a mano.** ",
         paste0("Lo que depende de una decisión propia va marcado como **supuesto del autor**; las referencias ",
                "del método se comprobaron el 2026-12-25 (sección 6). Sin p-valores: los días de un mismo animal no son ",
                "independientes y la incertidumbre se da con intervalos por *bootstrap* de animales enteros."), "",
         "## 1. Datos", "",
         sprintf(paste0("- Escenario **%s** (P5t sin los días parados de Kika, ver `docs/informes/exploratorio.md`), fondo ",
                        "**`%s`** (10 puntos por animal-día, radio P95), estadio **%s**."), ESCENARIO, CONJUNTO, GRUPO),
         "- Respuesta: uso (1 = presencia del animal-día; 0 = punto de fondo de la misma fecha). Estrato = animal-día.",
         paste0("- Predictores: log10 chl (a) y log10 profundidad, **estandarizados** (media 0, DE 1) con todas las ",
                "filas del modelo. Los coeficientes son por 1 DE:"),
         sprintf("    - log10 chl (a): media %s, DE %s (1 DE = clorofila × %s).", num(est$esc$chl[1], 3),
                 num(est$esc$chl[2], 3), num(10^est$esc$chl[2], 2)),
         sprintf("    - log10 profundidad: media %s, DE %s (1 DE = profundidad × %s).", num(est$esc$lprof[1], 3),
                 num(est$esc$lprof[2], 3), num(10^est$esc$lprof[2], 2)),
         sprintf(paste0("- Antes de quitar NaN: %d animales, %s animal-días, %s puntos de fondo. Se quitan %d presencias ",
                        "sin clorofila o sin profundidad (celdas de tierra; su estrato entero sale) y los puntos de fondo ",
                        "sin dato."), n0$animales, ent(n0$estratos), ent(n0$fondo), nrow(est$sin_dato)),
         paste0("- La referencia (solo clorofila) se ajusta en **las mismas filas** que el principal, para que la ",
                "diferencia entre sus coeficientes de clorofila mida solo el efecto de meter la profundidad."), "")
  L <- c(L, "Animales y días por modelo (los dos modelos usan las mismas filas):", "",
         tabla(c("Modelo", "Animales", "Animal-días (estratos)", "Puntos de fondo", "Filas"),
               lapply(names(MODELOS), function(nm) c(nm, uniqueN(d$animal), ent(uniqueN(d$estrato)),
                                                     ent(sum(d$uso == 0)), ent(nrow(d))))), "",
         "Animal-días por animal:", "",
         tabla(c("Animal", "Días", "Cuota"), lapply(seq_len(nrow(dias)), function(i)
           c(sprintf("`%s`", dias$animal[i]), dias$N[i], paste0(num(100 * dias$N[i] / sum(dias$N), 1), " %")))), "")

  L <- c(L, "## 2. Método", "",
         paste0("- **Modelo de un paso (Muff, Signer y Fieberg 2020, *J Anim Ecol*, doi:10.1111/1365-2656.13087)**: `glmmTMB`, familia ",
                "Poisson, `uso ~ -1 + chl + lprof + (1 | estrato) + (0 + chl | animal) + (0 + lprof | animal)`. El ",
                "intercepto por estrato tiene la varianza **fijada** en 10^6 (no se estima), con lo que equivale a una ",
                "logística condicional por animal-día. Las pendientes aleatorias por animal son independientes entre ",
                "sí. No hay intercepto aleatorio del animal: lo absorbe el estrato."),
         paste0("- **Dos pasos (contraste)**: un `clogit` por animal (`survival`, estrato = animal-día) y combinación ",
                "de los coeficientes por efectos aleatorios de **DerSimonian-Laird** (media ponderada por 1 / (EE² + τ²) ",
                "y desviación entre animales τ). **Supuesto del autor**: es la combinación de metaanálisis estándar; el ",
                "método en dos pasos de Craiu et al. 2011 (paquete `TwoStepCLogit`) usa otro estimador, con un ",
                sprintf("algoritmo EM. Solo entran animales con ≥ %d animal-días (supuesto del autor).", MIN_ESTRATOS_CLOGIT)),
         sprintf(paste0("- **Intervalos**: *bootstrap* de animales enteros, %s réplicas, semilla `%d`. En cada réplica se ",
                        "sortean %d animales con reemplazo (un animal repetido entra como animales distintos) y se ",
                        "reajustan los dos modelos y los dos pasos con la estandarización original. IC = percentiles ",
                        "2,5 y 97,5 de las réplicas que convergen. Al remuestrear animales se respeta la dependencia ",
                        "entre los días de un mismo animal."), ent(B), SEMILLA, uniqueN(d$animal)),
         paste0("- Los IC de Wald de `glmmTMB` se dan solo para comparar: dependen de que el modelo esté bien ",
                "especificado (días independientes dentro de cada animal, dada su pendiente) y de la aproximación normal, ",
                "que con 11 animales es dudosa."), "")

  # coeficientes
  fila <- function(nm, v) {
    m <- est$fit[[nm]]; w <- est$wald[[nm]]
    c(nm, NOMBRES[v], num(m$beta[v]), ic(bt[[paste0(nm, ".beta.", v)]][if (nm == "principal") okp else okr]),
      sprintf("[%s; %s]", num(w[v, 1]), num(w[v, 2])), num(exp(m$beta[v])),
      num(m$sd[v]), ic(bt[[paste0(nm, ".sd.", v)]][if (nm == "principal") okp else okr]),
      num(est$dp[[nm]]$beta[v]), ic(bt[[paste0(nm, ".dpbeta.", v)]]), num(est$dp[[nm]]$tau[v]),
      ic(bt[[paste0(nm, ".dptau.", v)]]))
  }
  filas <- list(fila("principal", "chl"), fila("principal", "lprof"), fila("referencia", "chl"))
  L <- c(L, "## 3. Coeficientes", "",
         paste0("β por 1 DE del predictor (escala log de la intensidad de uso). exp(β) = fuerza de selección relativa: ",
                "cuántas veces es más probable usar un punto con +1 DE frente a otro igual en lo demás y disponible el ",
                "mismo día. DE pendiente = desviación estándar entre animales de su pendiente (la varianza entre ",
                "animales es su cuadrado)."), "",
         tabla(c("Modelo", "Predictor", "β (1 paso)", "IC 95 % bootstrap", "IC 95 % Wald (solo comparar)", "exp(β)",
                 "DE pendiente entre animales", "IC 95 % bootstrap", "β (2 pasos)", "IC 95 % bootstrap",
                 "τ (2 pasos)", "IC 95 % bootstrap"), filas, c("---", "---", rep("---:", 10))), "")
  dif <- bt$referencia.beta.chl - bt$principal.beta.chl
  L <- c(L, sprintf(paste0("Cambio del coeficiente de la clorofila al meter la profundidad (referencia − principal, ",
                           "1 paso): %s, IC 95 %% bootstrap %s (misma réplica en los dos modelos)."),
                    num(est$fit$referencia$beta["chl"] - est$fit$principal$beta["chl"]), ic(dif[okp & okr])), "")
  L <- c(L, "Varianza entre animales (1 paso, principal): ",
         paste0("- ", NOMBRES, ": DE ", num(est$fit$principal$sd[names(NOMBRES)], 3), ", varianza ",
                num(est$fit$principal$sd[names(NOMBRES)]^2, 3), "."), "")

  # convergencia
  L <- c(L, "## 4. Convergencia y bootstrap", "",
         sprintf("- Ajuste con todos los datos: principal %s; referencia %s.",
                 if (est$fit$principal$ok) "converge (Hessiana definida positiva)" else "**NO converge**",
                 if (est$fit$referencia$ok) "converge" else "**NO converge**"),
         sprintf("- Réplicas que convergen: principal %s de %s; referencia %s de %s. Las que no, se descartan.",
                 ent(sum(okp)), ent(B), ent(sum(okr)), ent(B)),
         sprintf(paste0("- Animales distintos por réplica: mediana %s (mín. %s, máx. %s) de %d. Un animal repetido ",
                        "cuenta como dos para la varianza entre animales, pero no aporta información nueva."),
                 median(bt$distintos), min(bt$distintos), max(bt$distintos), uniqueN(d$animal)),
         sprintf("- Réplicas con DE de alguna pendiente < 0,01 (varianza en el borde, cero en la práctica): %s de %s.",
                 ent(sum(okp & (bt$principal.sd.chl < 0.01 | bt$principal.sd.lprof < 0.01))), ent(sum(okp))), "")

  # clogit por animal
  pa_p <- dcast(pa[modelo == "principal"], animal + estratos ~ var, value.var = c("beta", "se"))
  pa_p <- pa_p[order(-estratos)]
  L <- c(L, "## 5. Paso 1: clogit por animal (modelo principal)", "",
         "β por 1 DE (misma estandarización que el modelo de un paso) y su error estándar (EE).", "",
         tabla(c("Animal", "Animal-días", "β chl", "EE chl", "β prof.", "EE prof."),
               lapply(seq_len(nrow(pa_p)), function(i) with(pa_p[i], c(sprintf("`%s`", animal), estratos,
                 num(beta_chl), num(se_chl), num(beta_lprof), num(se_lprof))))), "")
  n_neg <- pa_p[, .(chl = sum(beta_chl < 0), lprof = sum(beta_lprof < 0))]
  L <- c(L, sprintf("Signo por animal: chl negativo en %d de %d; profundidad negativa en %d de %d.",
                    n_neg$chl, nrow(pa_p), n_neg$lprof, nrow(pa_p)), "")

  L <- c(L, "## 6. Lectura y dudas", "", ctx$lectura, "")
  L <- c(L, "## 7. Reproducibilidad", "",
         sprintf("- R %s (`paquetes.R` fija R %s). Paquetes usados:", paste(R.version$major, R.version$minor, sep = "."),
                 R_VERSION),
         paste0("    - ", names(PAQUETES), " ", sapply(names(PAQUETES), function(p) packageDescription(p)$Version),
                ifelse(sapply(names(PAQUETES), function(p) packageDescription(p)$Version == PAQUETES[[p]]), "",
                       " **(no coincide con paquetes.R)**")),
         "- Instalación fijada: `Rscript src/modelo/instalar.R`. Contenedor: servicio `modelo` de `docker-compose.yml`.",
         "- Salidas en `DATOS_DIR/processed/modelos/`: `coeficientes.csv`, `bootstrap.csv`, `clogit_por_animal.csv`.", "")
  writeLines(enc2utf8(L), INFORME, useBytes = TRUE)
  message("informe: ", INFORME)
}

lectura <- function(est, bt) {
  okp <- bt$principal.ok == 1
  q <- function(x) quantile(x[is.finite(x)], c(0.025, 0.975), names = FALSE)
  cubre0 <- function(x) { r <- q(x); r[1] < 0 && r[2] > 0 }
  b <- est$fit$principal$beta; s <- est$fit$principal$sd
  frase_ic <- function(v) {
    x <- bt[[paste0("principal.beta.", v)]][okp]
    if (cubre0(x)) sprintf("el IC bootstrap **incluye el 0** (%s): la estimación es imprecisa con 11 animales",
                           ic(x)) else
      sprintf("el IC bootstrap **no incluye el 0** (signo %s)", if (b[v] > 0) "positivo" else "negativo")
  }
  # síntesis con los rangos de src/modelo/sensibilidades.R (sin «dejar uno fuera»), si ya se ha ejecutado
  f_sens <- file.path(dir_datos(), "processed", "modelos", "sensibilidades.csv")
  sintesis <- if (file.exists(f_sens)) {
    sv <- fread(f_sens)[!startsWith(id, "sin_")]
    sprintf(paste0("- **Síntesis**: Con 11 juveniles, la estimación del efecto de la clorofila es positiva en todas las ",
                   "variantes (β entre %s y %s por DE) pero imprecisa; sin controlar la profundidad ",
                   "sale mayor (%s–%s). Parte de esa diferencia puede deberse a la cercanía a la costa, pero su tamaño es incierto. ",
                   "(%d variantes de `docs/informes/sensibilidades.md`.)"),
            num(min(sv$b_chl)), num(max(sv$b_chl)), num(min(sv$b_chl_ref)), num(max(sv$b_chl_ref)), nrow(sv))
  } else "- **Síntesis**: pendiente de ejecutar `src/modelo/sensibilidades.R`."
  ancho <- function(x) diff(q(x))
  w <- est$wald$principal
  r_ancho <- sapply(c("chl", "lprof"), function(v) ancho(bt[[paste0("principal.beta.", v)]][okp]) / unname(diff(w[v, ])))
  dif <- (bt$referencia.beta.chl - bt$principal.beta.chl)[okp & bt$referencia.ok == 1]
  c(sintesis,
    sprintf("- **Clorofila (principal)**: β = %s por DE; %s.", num(b["chl"]), frase_ic("chl")),
    sprintf("- **Profundidad (principal)**: β = %s por DE; %s.", num(b["lprof"]), frase_ic("lprof")),
    sprintf(paste0("- **Referencia frente a principal**: al meter la profundidad, el β de la clorofila pasa de %s a %s ",
                   "(%s). La confusión con la profundidad va en el sentido esperado (parte del «efecto clorofila» de la ",
                   "referencia es profundidad), pero su tamaño es incierto."),
            num(est$fit$referencia$beta["chl"]), num(b["chl"]),
            if (cubre0(dif)) "el IC bootstrap de la diferencia incluye el 0" else "el IC bootstrap de la diferencia no incluye el 0"),
    sprintf(paste0("- **Bootstrap frente a Wald**: el IC bootstrap mide %s (chl) y %s (prof.) veces el de Wald. %s ",
                   "Con 11 animales, el bootstrap de percentiles tiende a quedarse algo corto (supuesto del autor), así ",
                   "que conviene leer los dos y quedarse con el más ancho como cota prudente."),
            num(r_ancho["chl"]), num(r_ancho["lprof"]),
            if (all(r_ancho > 0.8 & r_ancho < 1.25)) paste0("Salen parecidos: las pendientes aleatorias ya recogen ",
              "la variación entre animales que el bootstrap captura remuestreándolos.") else
              "No se parecen: uno de los dos supuestos falla y hay que mirar por qué."),
    sprintf("- **Uno frente a dos pasos**: chl %s frente a %s; profundidad %s frente a %s. %s",
            num(b["chl"]), num(est$dp$principal$beta["chl"]), num(b["lprof"]), num(est$dp$principal$beta["lprof"]),
            if (max(abs(b - est$dp$principal$beta[names(b)])) < 0.1)
              "Coinciden (diferencia < 0,1): el resultado no depende de cómo se reparte el peso entre animales." else
              "**No coinciden** (diferencia ≥ 0,1): el resultado depende del método; hay que mirar qué animales pesan."),
    sprintf(paste0("- **Heterogeneidad entre animales**: DE de la pendiente %s (chl) y %s (prof.), frente a β de %s y ",
                   "%s. Una DE del orden de β o mayor quiere decir que los animales no seleccionan igual: la media es ",
                   "poco representativa de cada uno."), num(s["chl"]), num(s["lprof"]), num(b["chl"]), num(b["lprof"])),
    paste0("- **Pocos animales**: 11 juveniles para estimar una media y dos varianzas. Con el *bootstrap* de animales, ",
           "una réplica tiene de media unos 7 animales distintos (los repetidos son idénticos entre sí), así que el IC de las ",
           "DE entre animales es orientativo y puede ir sesgado hacia abajo (supuesto del autor). El de β, con 11 ",
           "unidades, también puede quedarse corto: es un intervalo honesto respecto a la dependencia entre días, no uno exacto."),
    paste0("- **Lo que no recoge el modelo**: el error Argos (sobre todo A/B, ~10 km) frente a celdas de ~1 km (clorofila) ",
           "y ~460 m (profundidad) lleva los coeficientes hacia 0; la escala del fondo (radio P95, ~55 km) está fija; ",
           "y las presencias en celdas de tierra salen (no tienen profundidad). Todo esto va a las sensibilidades."),
    paste0("- **Referencias del método** (comprobadas el 2026-12-25): Muff, Signer y Fieberg (2020), *J Anim Ecol* 89(1): 80–92, ",
           "doi:10.1111/1365-2656.13087; Craiu, Duchesne, Fortin y Baillargeon (2011), *J Comput Graph Stat* 20(3): 767–784, ",
           "doi:10.1198/jcgs.2011.09189."),
    paste0("- **Sensibilidades**: escenario, radio y tamaño del fondo, variante (c) de clorofila, distancia a costa, ",
           "solo clases 3/2/1, tope de días y dejar fuera un animal, en `docs/informes/sensibilidades.md` ",
           "(`src/modelo/sensibilidades.R`). Sin Yaiza no aplica: es adulta."))
}

# ------------------------------------------------------------------- main
main <- function() {
  est <- cargar()
  d <- est$d
  message(sprintf("datos: %d animales, %d estratos, %d filas", uniqueN(d$animal), uniqueN(d$estrato), nrow(d)))
  est$fit <- list(); est$wald <- list(); est$dp <- list(); pa <- list()
  for (nm in names(MODELOS)) {
    vars <- MODELOS[[nm]]
    m <- ajustar_muff(d, vars)
    est$fit[[nm]] <- m
    est$wald[[nm]] <- confint(m$modelo, parm = vars, method = "wald")[vars, 1:2, drop = FALSE]
    pa[[nm]] <- clogit_animal(d, vars)[, modelo := nm]
    dp <- dos_pasos(pa[[nm]])
    est$dp[[nm]] <- list(beta = setNames(dp$beta, dp$var), tau = setNames(dp$tau, dp$var))
    message(nm, ": beta ", paste(names(m$beta), num(m$beta, 3), collapse = ", "), "; sd ", paste(num(m$sd, 3), collapse = ", "),
            "; ok ", m$ok)
  }
  pa <- rbindlist(pa)
  bt <- bootstrap(d, B)
  salida <- file.path(dir_datos(), "processed", "modelos")
  fwrite(bt, file.path(salida, "bootstrap.csv"))
  fwrite(pa, file.path(salida, "clogit_por_animal.csv"))
  fwrite(rbindlist(lapply(names(MODELOS), function(nm) data.table(
    modelo = nm, var = MODELOS[[nm]], beta_1paso = est$fit[[nm]]$beta, sd_animal = est$fit[[nm]]$sd,
    wald_inf = est$wald[[nm]][, 1], wald_sup = est$wald[[nm]][, 2],
    beta_2pasos = est$dp[[nm]]$beta[MODELOS[[nm]]], tau_2pasos = est$dp[[nm]]$tau[MODELOS[[nm]]]))),
    file.path(salida, "coeficientes.csv"))
  escribir_informe(list(d = d, est = est, bt = bt, pa = pa, n0 = est$n0, lectura = lectura(est, bt)))
}

if (sys.nframe() == 0) main()  # con source() desde sensibilidades.R solo se cargan las funciones
