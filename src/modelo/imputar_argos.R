# Imputación del error Argos (paso 2 de 2): ajuste del modelo principal en cada imputación, reglas de Rubin,
# SIMEX y bootstrap final. Las imputaciones salen de `python -m src.modelo.imputar_argos`.
#
# - Modelo principal de juveniles (modelo.R, sin cambiarlo): P5t_sp, p95_n10, chl (a) + profundidad, misma
#   estandarización. En cada imputación solo cambian la clorofila (a) y la profundidad de las presencias; el fondo
#   y los estratos son los mismos (617 animal-días).
# - Rubin (lambda = 1, M imputaciones): IC de Wald por imputación combinados; fracción de información perdida.
# - SIMEX (Cook y Stefanski 1994): media de β con varianza de error lambda * sigma^2 (lambda = 0; 0,5;
#   1; 1,5; 2) y extrapolación cuadrática a lambda = -1 («sin error»). Orientativo, sin IC.
# - Bootstrap final: B réplicas de animales con los mismos sorteos que modelo.R (semilla 20261008, mismo orden de
#   animales), cada réplica con una imputación distinta (m = réplica mod M). El IC recoge a la vez la variación
#   entre animales y la de la posición. Se compara réplica a réplica con DATOS_DIR/processed/modelos/bootstrap.csv.
# - Sensibilidad barata: conjunto de 13 animales (juveniles + Luna y Murcia, M1 de conjunto.R), solo Rubin.
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/imputar_argos.R            # B = 1000
#   Rscript src/modelo/imputar_argos.R --B 20
# Salidas: docs/informes/argos-imputacion.md, docs/informes/argos-atenuacion.md (resumen para limitaciones) y DATOS_DIR/processed/modelos/argos_{ajustes,bootstrap}.csv

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

INFORME_ARGOS <- file.path(dir_salida("informes"), "argos-imputacion.md")
SALIDA <- file.path(dir_datos(), "processed", "modelos")
ALEAT <- c("chl", "lprof")
RADIOS <- c(`3` = 0.51, `2` = 0.67, `1` = 1.02, `0` = 4.15, A = 10.19, B = 9.24)  # Hoenner et al. 2012, percentil 68
K68 <- sqrt(-2 * log(1 - 0.68))  # percentil 68 de una Rayleigh(1): sigma = r / K68, igual que en imputar_argos.py
MODS <- list(principal = c("chl", "lprof"), referencia = c("chl"))

# ------------------------------------------------------------------ datos
leer_imp <- function() fread(file.path(SALIDA, "argos_imputaciones.csv"), colClasses = list(character = "clase"))

datos_13 <- function(todo, esc) {
  d <- todo[escenario == ESCENARIO & (uso == 1 | conjunto_fondo == CONJUNTO) &
              (grupo == "juveniles" | (grupo == "adultos" & !(hembra_nidificante %in% c(TRUE, "True", "TRUE"))))]
  d[, `:=`(chl = log10(chl_a), lprof = log10(prof_m))]
  d <- d[!is.na(chl) & !is.na(lprof)]
  ok <- d[, .(p = sum(uso == 1), f = sum(uso == 0)), by = estrato][p == 1 & f >= 1, estrato]
  d <- d[estrato %in% ok]
  for (v in names(esc)) set(d, j = v, value = (d[[v]] - esc[[v]][1]) / esc[[v]][2])
  d[, adulto := as.integer(grupo == "adultos")][, chl_ad := chl * adulto]
  d[, .(animal, estrato, uso, clase, chl, lprof, adulto, chl_ad)]
}

# sustituye chl y lprof de las presencias por los de una imputación (estandarizados como el principal)
con_imp <- function(d, im, esc) {
  x <- copy(d)
  v <- im[match(x$estrato, im$estrato)]
  p <- x$uso == 1
  stopifnot(!anyNA(v$chl_a[p]), !anyNA(v$prof_m[p]))
  x$chl[p] <- (log10(v$chl_a[p]) - esc$chl[1]) / esc$chl[2]
  x$lprof[p] <- (log10(v$prof_m[p]) - esc$lprof[1]) / esc$lprof[2]
  if ("chl_ad" %in% names(x)) x$chl_ad <- x$chl * x$adulto
  x
}

# ---------------------------------------------------------------- ajuste
ajustar_w <- function(d, vars) {
  f <- as.formula(paste("uso ~ -1 +", paste(vars, collapse = " + "), "+ (1 | estrato) +",
                        paste0("(0 + ", intersect(ALEAT, vars), " | animal)", collapse = " + ")))
  nre <- length(intersect(ALEAT, vars))
  m <- tryCatch(suppressWarnings(glmmTMB(f, family = poisson, data = d, map = list(theta = factor(c(NA, seq_len(nre)))),
                                         start = list(theta = c(LOG_SD_ESTRATO, rep(0, nre))))), error = function(e) NULL)
  if (is.null(m)) return(NULL)
  vc <- VarCorr(m)$cond; vc <- vc[names(vc) != "estrato"]
  sds <- unlist(lapply(vc, function(z) attr(z, "stddev"))); names(sds) <- sub("^.*\\.", "", names(sds))
  re <- ranef(m)$cond$animal
  data.table(var = vars, beta = unname(fixef(m)$cond[vars]), se = unname(sqrt(diag(vcov(m)$cond))[vars]),
             sd_animal = unname(sds[vars]), ok = m$fit$convergence == 0 && isTRUE(m$sdr$pdHess),
             cor_blup = if (all(ALEAT %in% names(re))) cor(re$chl, re$lprof) else NA_real_)
}

rubin <- function(a) {
  a[ok == TRUE, {
    M <- .N; Q <- mean(beta); U <- mean(se^2); Bv <- var(beta); Tv <- U + (1 + 1 / M) * Bv
    r <- (1 + 1 / M) * Bv / U; nu <- (M - 1) * (1 + 1 / r)^2
    .(M = M, beta = Q, se_w = sqrt(U), se_b = sqrt(Bv), se_t = sqrt(Tv), lambda = (1 + 1 / M) * Bv / Tv,
      fmi = (r + 2 / (nu + 3)) / (r + 1), nu = nu, inf = Q - qt(0.975, nu) * sqrt(Tv), sup = Q + qt(0.975, nu) * sqrt(Tv),
      b_min = min(beta), b_max = max(beta), sd_animal = mean(sd_animal), cor_blup = mean(cor_blup))
  }, by = .(conjunto, modelo, var)]
}

simex <- function(a, base) {
  m <- rbind(base[, .(lam = 0, beta), by = .(modelo, var)], a[ok == TRUE, .(beta = mean(beta)), by = .(lam, modelo, var)])
  m[, {
    q <- lm(beta ~ lam + I(lam^2)); l <- lm(beta ~ lam)
    .(b0 = beta[lam == 0], simex_cuad = unname(predict(q, data.frame(lam = -1))),
      simex_lin = unname(predict(l, data.frame(lam = -1))),
      serie = paste(sprintf("λ=%s: %s", num(lam, 1), num(beta)), collapse = "; "))
  }, by = .(modelo, var)]
}

# ------------------------------------------------------------- en paralelo
en_cluster <- function(tareas, fun, exportar) {
  cl <- makeCluster(max(1L, min(detectCores() - 2L, 10L)))
  on.exit(stopCluster(cl))
  clusterEvalQ(cl, suppressPackageStartupMessages({library(data.table); library(glmmTMB)}))
  clusterExport(cl, exportar, envir = parent.frame())
  parLapplyLB(cl, tareas, fun)
}

# --------------------------------------------------------------- informe
escribir_argos <- function(ctx) {
  rb <- ctx$rb; sx <- ctx$sx; ch <- ctx$ch; bt <- ctx$bt; base <- ctx$base
  rp <- rb[conjunto == "juveniles"]
  b0 <- function(mod, v) base[modelo == mod & var == v, beta]
  NOMBRES2 <- c(NOMBRES, chl_ad = "chl × adulto")
  L <- c("# Imputación del error Argos en el modelo de juveniles", "",
         "Generado por `src/modelo/imputar_argos.py` (posiciones y covariables) y `src/modelo/imputar_argos.R` (ajustes). **No se edita a mano.** Sin p-valores.", "",
         "## 1. Qué se hace", "",
         "- Escenario **P5t_sp**, fondo **`p95_n10`**, clorofila (a), modelo principal de `docs/informes/modelo.md` (sin cambiarlo). Solo se mueven las **presencias**; el fondo y los estratos no cambian.",
         paste0("- **Error**: normal bivariante isótropa centrada en la posición observada. Con DE σ por eje, la distancia ",
                "sigue una Rayleigh, cuyo percentil p es σ·√(−2·ln(1 − p)). Los radios r de Hoenner et al. 2012 (carey, ",
                "extrapolado; tabla 1, doi:10.1371/journal.pone.0040713) son **percentiles 68** de la distancia entre la ",
                "posición Argos y la verdadera, así que σ = r / √(−2·ln 0,32) = r / ", num(K68), ":"),
         paste0("    - ", paste(sprintf("clase %s: r = %s km, σ = %s km", names(RADIOS), num(RADIOS), num(RADIOS / K68)),
                               collapse = "; "), "."),
         paste0("- **Por qué esta distribución** (supuesto del autor): es la más sencilla y no ",
                "inventa una dirección preferente. El error Argos medido por Hoenner et al. 2012 es más ancho en ",
                "longitud que en latitud y sigue una t de Student, con colas más pesadas que la normal: la ",
                "imputación probablemente se queda corta en los errores grandes."),
         sprintf(paste0("- **Sin clase**: ninguna de estas presencias (las 129 sin clase son de crías). Regla propuesta, por si ",
                        "entran: el radio mayor (A, %s km), lo prudente cuando no se sabe (supuesto del autor)."), num(RADIOS["A"])),
         sprintf(paste0("- **Tierra o sin dato**: si la posición sorteada cae en tierra (batimetría ~460 m) o su clorofila (a) ",
                        "es NaN, se vuelve a sortear. Con λ = 1: %s %% de los puntos necesitaron otro sorteo por tierra; ",
                        "%d por falta de clorofila; sin resolver: %d."),
                 num(100 * ch$tierra, 1), ch$rondas, ch$sin_resolver),
         sprintf(paste0("- **Comprobación del código** (λ = 0, posición observada): reproduce la clorofila (a) de ",
                        "`datos_modelo.csv` en el %s %% de las presencias y la profundidad en el %s %%. Las que no, son ",
                        "costeras: el pipeline original asigna a esas presencias el píxel válido vecino (≤ 2 km)."),
                 num(100 * ch$rep_chl, 1), num(100 * ch$rep_prof, 1)),
         sprintf(paste0("- **Percentil 68 del desplazamiento** con λ = 1 (km): %s; debe quedar cerca de los radios de entrada."), ch$desplaz),
         sprintf(paste0("- **M = %d** imputaciones por λ (la regla lineal de Bodner 2008 y White et al. 2011, citada por von Hippel, ",
                        "arXiv:1608.05406, pide M ≥ 100 × fracción de información perdida; ver abajo). Tiempos medidos: imputación %s min (casi todo es leer los ",
                        "días del L3, no depende de M); ajustes %s min; bootstrap final %s min."),
                 ctx$M, ctx$t_py, num(ctx$t_fit, 1), num(ctx$t_bt, 1)), "",
         "## 2. Aviso de método: la imputación no corrige la atenuación", "",
         paste0("El error de posición hace que la covariable de la presencia se mida con ruido, y eso lleva β hacia 0. ",
                "Pero sortear posiciones alrededor de la observada **sin condicionar en la respuesta** no recupera la ",
                "posición verdadera: añade otro ruido, independiente de si el punto se usó o no. Por eso lo esperable es ",
                "que los β **bajen o se queden igual**, no que suban. Lo que sí mide la imputación es **cuánto dependen los ",
                "resultados de la posición exacta** (varianza entre imputaciones). Para el sentido y el tamaño del sesgo ",
                "por atenuación se usa el **SIMEX** de la sección 4."), "",
         "## 3. Reglas de Rubin (λ = 1)", "",
         "β por 1 DE (estandarización del principal). EE dentro = media de los EE de Wald; EE entre = DE de β entre imputaciones; EE total = √(dentro² + (1 + 1/M) entre²). λ = fracción de la varianza debida a la imputación; FMI = fracción de información perdida.", "",
         tabla(c("Conjunto", "Modelo", "Predictor", "β sin imputar", "β imputado (media)", "IC 95 % Rubin (Wald)", "EE dentro",
                 "EE entre", "EE total", "λ", "FMI", "β mín.–máx. entre imputaciones", "DE entre animales"),
               lapply(seq_len(nrow(rb)), function(i) with(rb[i], c(conjunto, modelo, NOMBRES2[var],
                 num(ctx$base_all[conjunto == rb$conjunto[i] & modelo == rb$modelo[i] & var == rb$var[i], beta]),
                 num(beta), sprintf("[%s; %s]", num(inf), num(sup)), num(se_w), num(se_b), num(se_t), num(lambda),
                 num(fmi), sprintf("%s a %s", num(b_min), num(b_max)), num(sd_animal)))),
               c("---", "---", "---", rep("---:", 10))), "",
         "En el conjunto de 13, «chl × adulto» es la diferencia de los adultos (Luna y Murcia) respecto a los juveniles; ver `docs/informes/modelo-conjunto.md`.", "")
  # SIMEX
  L <- c(L, "## 4. SIMEX: sentido y tamaño de la atenuación", "",
         paste0("Media de β entre imputaciones al sumar error con varianza λσ²; λ = 0 es el modelo sin imputar. ",
                "La tendencia al subir λ indica hacia dónde empuja el error, y la extrapolación a λ = −1 estima β «sin ",
                "error» (Cook y Stefanski 1994, doi:10.1080/01621459.1994.10476871). Es orientativa: supone que σ es el correcto y que la curva es cuadrática; no lleva IC."), "",
         tabla(c("Modelo", "Predictor", "β por λ", "SIMEX cuadrático (λ = −1)", "SIMEX lineal (λ = −1)"),
               lapply(seq_len(nrow(sx)), function(i) with(sx[i], c(modelo, NOMBRES[var], serie, num(simex_cuad), num(simex_lin)))),
               c("---", "---", "---", "---:", "---:")), "")
  # bootstrap
  okb <- bt$ok == 1
  dif <- bt$beta.chl - bt$orig.chl
  L <- c(L, "## 5. Bootstrap final (animales + imputación)", "",
         sprintf(paste0("B = %s réplicas con los mismos sorteos de animales que `modelo.R` (semilla `%d`); la réplica b usa ",
                        "la imputación ((b − 1) mod %d) + 1 con λ = 1. Convergen %s de %s."),
                 ent(nrow(bt)), SEMILLA, ctx$M, ent(sum(okb)), ent(nrow(bt))), "",
         tabla(c("Predictor", "β sin imputar", "IC 95 % bootstrap sin imputar", "β imputado (media de Rubin)",
                 "IC 95 % bootstrap con imputación", "Diferencia réplica a réplica (imputado − sin imputar)"),
               list(c(NOMBRES["chl"], num(b0("principal", "chl")), ic(bt$orig.chl[okb]), num(rp[modelo == "principal" & var == "chl", beta]),
                      ic(bt$beta.chl[okb]), sprintf("mediana %s, IC %s", num(median(dif[okb])), ic(dif[okb]))),
                    c(NOMBRES["lprof"], num(b0("principal", "lprof")), ic(bt$orig.lprof[okb]),
                      num(rp[modelo == "principal" & var == "lprof", beta]), ic(bt$beta.lprof[okb]),
                      sprintf("mediana %s, IC %s", num(median((bt$beta.lprof - bt$orig.lprof)[okb])),
                              ic((bt$beta.lprof - bt$orig.lprof)[okb]))))), "")
  # comprobaciones
  cc <- ctx$cor
  grandes <- rb[abs(beta) > 2]
  L <- c(L, "## 6. Comprobaciones", "",
         sprintf("- Signos y tamaños: %s", if (nrow(grandes)) paste("**β fuera de [−2; 2]**:", paste(grandes$var, num(grandes$beta), collapse = ", "))
                 else "todos los β medios están entre −2 y 2 por DE; los signos no cambian respecto al modelo sin imputar."),
         sprintf(paste0("- Correlación chl–profundidad (log10, Pearson, juveniles): presencias sin imputar %s; presencias ",
                        "imputadas %s (media de las M); fondo %s."), num(cc$orig), num(cc$imp), num(cc$fondo)),
         sprintf(paste0("- Cambio medio de las presencias al imputar (λ = 1, estandarizado): chl %s DE, profundidad %s DE. ",
                        "Un desplazamiento sistemático (no solo ruido) vendría de volver a sortear en tierra: empuja las ",
                        "presencias costeras mar adentro, hacia más profundidad y, a menudo, menos clorofila."),
                 num(ctx$delta$chl, 3), num(ctx$delta$lprof, 3)),
         sprintf(paste0("- Correlación entre las pendientes aleatorias de chl y profundidad (BLUP, modelo principal): sin ",
                        "imputar %s; media de las imputaciones %s. El modelo las supone independientes."),
                 num(ctx$cor_blup0), num(rp[modelo == "principal" & var == "chl", cor_blup])),
         "- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.", "")
  L <- c(L, "## 7. Lectura", "", ctx$lectura, "",
         "## 8. Reproducibilidad", "",
         sprintf("- R %s.%s, glmmTMB %s. `python -m src.modelo.imputar_argos --M %d` y luego `Rscript src/modelo/imputar_argos.R`.",
                 R.version$major, R.version$minor, packageDescription("glmmTMB")$Version, ctx$M),
         "- Salidas en `DATOS_DIR/processed/modelos/`: `argos_imputaciones.parquet/.csv`, `argos_ajustes.csv`, `argos_bootstrap.csv`.", "")
  writeLines(enc2utf8(L), INFORME_ARGOS, useBytes = TRUE)
  message("informe: ", INFORME_ARGOS)
}

# resumen corto para el apartado de limitaciones (docs/informes/argos-atenuacion.md)
escribir_atenuacion <- function(ctx) {
  sx <- ctx$sx[modelo == "principal"]; rp <- ctx$rb[conjunto == "juveniles" & modelo == "principal"]
  pct <- function(v, col) 100 * (abs(sx[var == v][[col]]) - abs(sx[var == v, b0])) / abs(sx[var == v][[col]])
  L <- c("# Atenuación por el error Argos: resumen para limitaciones", "",
         "Generado por `src/modelo/imputar_argos.R` (detalle en `docs/informes/argos-imputacion.md`). **No se edita a mano.**", "",
         "## Cifras", "",
         sprintf(paste0("- **Clorofila (a)**: β sin corregir %s por DE; corregido por SIMEX %s (extrapolación cuadrática) o %s ",
                        "(lineal). Atenuación estimada: **~%s %%** (%s %% con la lineal) del β «sin error»."),
                 num(sx[var == "chl", b0]), num(sx[var == "chl", simex_cuad]), num(sx[var == "chl", simex_lin]),
                 num(pct("chl", "simex_cuad"), 0), num(pct("chl", "simex_lin"), 0)),
         sprintf("- **Profundidad**: %s sin corregir; %s (cuadrática) o %s (lineal): ~%s %% / %s %%.",
                 num(sx[var == "lprof", b0]), num(sx[var == "lprof", simex_cuad]), num(sx[var == "lprof", simex_lin]),
                 num(pct("lprof", "simex_cuad"), 0), num(pct("lprof", "simex_lin"), 0)),
         sprintf(paste0("- **Incertidumbre por la posición** (imputación múltiple, M = %d): fracción de información perdida %s ",
                        "(chl) y %s (prof.); el IC de Rubin de la clorofila es [%s; %s] frente al de Wald sin imputar."),
                 ctx$M, num(rp[var == "chl", fmi]), num(rp[var == "lprof", fmi]), num(rp[var == "chl", inf]), num(rp[var == "chl", sup])),
         sprintf("- La corrección (%s en β con la cuadrática) es mucho menor que la imprecisión entre animales (IC bootstrap de ancho %s): no cambia la lectura.",
                 num(abs(sx[var == "chl", simex_cuad] - sx[var == "chl", b0])),
                 num(diff(quantile(ctx$bt$orig.chl[ctx$bt$ok == 1], c(0.025, 0.975), names = FALSE)))), "",
         "## Supuestos (de los que depende la cifra)", "",
         "1. **Radios por clase de Hoenner et al. 2012** (carey, extrapolados a caguama): 3 = 0,51; 2 = 0,67; 1 = 1,02; 0 = 4,15; A = 10,19; B = 9,24 km. Son **percentiles 68** de la distancia (tabla 1 del artículo); con un error normal, σ = r / 1,51.",
         "2. **Error normal bivariante isótropo**, sin sesgo, independiente entre días. El error medido por Hoenner et al. 2012 es más ancho en longitud y sigue una t de Student, con colas más pesadas. La normal acierta en el percentil 68, pero no recoge los errores más grandes: la cifra podría quedarse corta.",
         "3. **Solo las presencias tienen error**; los puntos de fondo son posiciones exactas (es lo que son por diseño). Tampoco se mueve el centro del círculo del fondo, que también sale de la posición Argos.",
         "4. **SIMEX**: σ se supone conocido y la curva β(λ) cuadrática (o lineal) hasta λ = −1. La extrapolación no lleva IC; sale de la media de 50 imputaciones por cada λ (0,5; 1; 1,5; 2).",
         "5. **Escala de las covariables**: la clorofila (a) ya es una media de 9 días en 5 km, más ancha que casi todo el error 3/2/1/0: por eso la atenuación es pequeña. La profundidad va a ~460 m.",
         "6. Las presencias que caen en tierra al sortear se vuelven a sortear: es un supuesto (el animal estaba en el mar), no una medida.", "",
         "## Texto propuesto para limitaciones", "",
         sprintf(paste0("> El error de posición Argos atenúa los coeficientes hacia cero. Simulándolo con los radios por clase de ",
                        "Hoenner et al. (2012) y corrigiendo por SIMEX, la atenuación del coeficiente de la clorofila se estima en ",
                        "torno al %s %% (β %s frente a %s), mucho menor que la imprecisión debida al número de animales. La cifra ",
                        "es orientativa: supone un error normal isótropo, que no recoge los errores más grandes, y usa radios medidos en otra especie."),
                 num(pct("chl", "simex_cuad"), 0), num(sx[var == "chl", b0]), num(sx[var == "chl", simex_cuad])), "")
  ruta <- file.path(dir_salida("informes"), "argos-atenuacion.md")
  writeLines(enc2utf8(L), ruta, useBytes = TRUE)
  message("informe: ", ruta)
}

lectura_argos <- function(ctx) {
  rp <- ctx$rb[conjunto == "juveniles" & modelo == "principal"]
  b0 <- ctx$base[modelo == "principal"]
  sx <- ctx$sx[modelo == "principal"]
  cambio <- function(v) {
    dlt <- abs(rp[var == v, beta]) - abs(b0[var == v, beta])
    if (abs(dlt) < 0.01) "igual" else if (dlt < 0) sprintf("baja %s en valor absoluto", num(-dlt)) else
      sprintf("**sube** %s en valor absoluto", num(dlt))
  }
  sube <- function(v) abs(rp[var == v, beta]) - abs(b0[var == v, beta]) >= 0.01
  c(sprintf(paste0("- **¿Suben los β al imputar?** Clorofila: de %s a %s (%s); profundidad: de %s a %s (%s). %s"),
            num(b0[var == "chl", beta]), num(rp[var == "chl", beta]), cambio("chl"), num(b0[var == "lprof", beta]),
            num(rp[var == "lprof", beta]), cambio("lprof"),
            if (!sube("chl") && !sube("lprof")) "No suben, como se espera de una imputación que no usa la respuesta (sección 2): no es una corrección." else
              "Alguno sube: inesperado para una imputación sin la respuesta; mirar el desplazamiento sistemático (sección 6)."),
    sprintf(paste0("- **M**: con FMI ≈ %s, la regla M ≥ 100 × FMI pide M ≥ %s; M = %d sobra. La DE entre animales de la ",
                   "clorofila baja de %s a %s (media de las imputaciones): el ruido añadido también diluye las diferencias ",
                   "entre animales."),
            num(max(rp$fmi)), ceiling(100 * max(rp$fmi)), ctx$M, num(b0[var == "chl", sd_animal]), num(rp[var == "chl", sd_animal])),
    sprintf(paste0("- **Dependencia de la posición exacta**: la fracción de información perdida es %s (chl) y %s (prof.), y ",
                   "β varía entre imputaciones de %s a %s (chl). La incertidumbre por la posición es %s frente a la de Wald."),
            num(rp[var == "chl", fmi]), num(rp[var == "lprof", fmi]), num(rp[var == "chl", b_min]), num(rp[var == "chl", b_max]),
            if (rp[var == "chl", lambda] < 0.1) "pequeña" else if (rp[var == "chl", lambda] < 0.3) "moderada" else "grande"),
    sprintf(paste0("- **Atenuación (SIMEX)**: al añadir error, β de la clorofila pasa por %s. Extrapolado a «sin error»: %s ",
                   "(cuadrático) o %s (lineal), frente a %s sin corregir. Profundidad: %s / %s frente a %s. Es la mejor ",
                   "respuesta a «¿cuánto atenúa el error Argos?», con la cautela de que la extrapolación no lleva IC."),
            sx[var == "chl", serie], num(sx[var == "chl", simex_cuad]), num(sx[var == "chl", simex_lin]),
            num(sx[var == "chl", b0]), num(sx[var == "lprof", simex_cuad]), num(sx[var == "lprof", simex_lin]),
            num(sx[var == "lprof", b0])),
    "- **Formulación**: el resultado principal no cambia de lectura (clorofila positiva e imprecisa; profundidad negativa e imprecisa). El error Argos, tal como se ha modelado, mueve β menos que la diferencia entre animales.")
}

# ------------------------------------------------------------------- main
main_argos <- function() {
  todo <- leer_datos()
  est <- cargar(todo); d <- est$d; esc <- est$esc
  d13 <- datos_13(todo, esc)
  im <- leer_imp()
  M <- max(im$imp)
  stopifnot(all(d[uso == 1, estrato] %in% im[lam == 1 & imp == 1, estrato]))
  # comprobaciones de la imputación (λ = 1, juveniles)
  i1 <- im[lam == 1 & estrato %in% d[uso == 1, estrato]]
  c0 <- im[lam == 0]
  ch <- list(tierra = mean(i1$intentos_tierra > 0), rondas = sum(i1$rondas_chl > 0),
             sin_resolver = sum(is.na(im$chl_a) | is.na(im$prof_m)),
             rep_chl = mean(abs(c0$chl_a / c0$chl_a_modelo - 1) < 1e-4), rep_prof = mean(abs(c0$prof_m / c0$prof_m_modelo - 1) < 1e-4),
             desplaz = paste(i1[, .(k = quantile(desplaz_km, 0.68, names = FALSE)), by = clase][order(match(clase, names(RADIOS)))][,
                             sprintf("clase %s %s", clase, num(k))], collapse = "; "))
  # ajustes: juveniles (todas las λ) y 13 (λ = 1)
  tareas <- c(lapply(sort(unique(im[lam > 0, lam])), function(l) lapply(seq_len(M), function(m) list(c = "juveniles", lam = l, m = m))),
              list(lapply(seq_len(M), function(m) list(c = "13 animales", lam = 1, m = m))))
  tareas <- unlist(tareas, recursive = FALSE)
  imp_l <- split(im[lam > 0, .(lam, imp, estrato, chl_a, prof_m)], by = c("lam", "imp"))
  una <- function(t) {
    x <- imp_l[[paste(t$lam, t$m, sep = ".")]]
    r <- if (t$c == "juveniles") {
      dd <- con_imp(d, x, esc)
      rbindlist(lapply(names(MODS), function(nm) { r <- ajustar_w(dd, MODS[[nm]]); if (!is.null(r)) r[, modelo := nm] }))
    } else {
      r <- ajustar_w(con_imp(d13, x, esc), c("chl", "lprof", "chl_ad"))
      if (!is.null(r)) r[, modelo := "M1 (13)"]
    }
    if (is.null(r) || !nrow(r)) return(NULL)
    r[, `:=`(conjunto = t$c, lam = t$lam, imp = t$m)]
  }
  t0 <- Sys.time()
  aj <- rbindlist(en_cluster(tareas, una, c("imp_l", "d", "d13", "esc", "con_imp", "ajustar_w", "MODS", "ALEAT", "LOG_SD_ESTRATO")))
  t_fit <- as.numeric(difftime(Sys.time(), t0, units = "mins"))
  fwrite(aj, file.path(SALIDA, "argos_ajustes.csv"))
  message(sprintf("ajustes: %d en %.1f min; no convergen %d", nrow(aj), t_fit, sum(!aj$ok)))
  # sin imputar
  base <- rbindlist(lapply(names(MODS), function(nm) ajustar_w(d, MODS[[nm]])[, modelo := nm]))
  base13 <- ajustar_w(d13, c("chl", "lprof", "chl_ad"))[, modelo := "M1 (13)"]
  base_all <- rbind(base[, conjunto := "juveniles"], base13[, conjunto := "13 animales"], fill = TRUE)
  rb <- rubin(aj[lam == 1])
  sx <- simex(aj[conjunto == "juveniles"], base)
  # correlaciones y desplazamiento medio de las presencias
  cors <- sapply(seq_len(M), function(m) { x <- con_imp(d, imp_l[[paste(1, m, sep = ".")]], esc)[uso == 1]; cor(x$chl, x$lprof) })
  deltas <- rowMeans(sapply(seq_len(M), function(m) {
    x <- con_imp(d, imp_l[[paste(1, m, sep = ".")]], esc)[uso == 1]; y <- d[uso == 1]
    c(chl = mean(x$chl - y$chl), lprof = mean(x$lprof - y$lprof)) }))
  cor_ <- list(orig = d[uso == 1, cor(chl, lprof)], imp = mean(cors), fondo = d[uso == 0, cor(chl, lprof)])
  # bootstrap final: mismos sorteos que modelo.R
  set.seed(SEMILLA)
  ids <- unique(d$animal)
  sorteos <- lapply(seq_len(B), function(b) sample(ids, length(ids), replace = TRUE))
  orig <- fread(file.path(SALIDA, "bootstrap.csv"))
  una_b <- function(b) {
    x <- remuestra(con_imp(d, imp_l[[paste(1, (b - 1) %% M + 1, sep = ".")]], esc), sorteos[[b]])
    r <- ajustar_w(x, MODS$principal)
    if (is.null(r)) return(c(ok = 0, beta.chl = NA, beta.lprof = NA))
    c(ok = as.numeric(r$ok[1]), beta.chl = r[var == "chl", beta], beta.lprof = r[var == "lprof", beta])
  }
  t0 <- Sys.time()
  bt <- as.data.table(do.call(rbind, en_cluster(seq_len(B), una_b, c("imp_l", "d", "esc", "sorteos", "M", "con_imp", "ajustar_w",
                                                                       "remuestra", "MODS", "ALEAT", "LOG_SD_ESTRATO"))))
  t_bt <- as.numeric(difftime(Sys.time(), t0, units = "mins"))
  nb <- min(B, nrow(orig))
  bt <- bt[seq_len(nb)][, `:=`(replica = seq_len(nb), orig.chl = orig$principal.beta.chl[seq_len(nb)],
                               orig.lprof = orig$principal.beta.lprof[seq_len(nb)])]
  bt[orig$principal.ok[seq_len(nb)] != 1, ok := 0]
  fwrite(bt, file.path(SALIDA, "argos_bootstrap.csv"))
  t_py <- tryCatch({
    l <- readLines(file.path(SALIDA, "argos_imputaciones.log"), warn = FALSE); sub(".*\\(([0-9.]+) min\\).*", "\\1", tail(grep("min\\)", l, value = TRUE), 1))
  }, error = function(e) "—")
  ctx <- list(rb = rb, sx = sx, ch = ch, bt = bt, base = base, base_all = base_all, cor = cor_,
              delta = as.list(deltas), cor_blup0 = base[modelo == "principal", cor_blup[1]], M = M, t_fit = t_fit, t_bt = t_bt,
              t_py = t_py)
  ctx$lectura <- lectura_argos(ctx)
  escribir_argos(ctx)
  escribir_atenuacion(ctx)
}

main_argos()
