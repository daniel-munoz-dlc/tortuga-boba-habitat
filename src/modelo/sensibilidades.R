# Sensibilidades del modelo de juveniles (src/modelo/modelo.R): se cambia una decisión cada vez y se reajusta todo.
#
# - Escenario: P5 y P5t en lugar de P5t_sp.
# - Fondo: radio p90 y p99 (n10); n5 y n20 (p95).
# - Clorofila: variante (c), L4 diario, en lugar de (a).
# - Distancia a costa en lugar de profundidad.
# - Error Argos: solo animal-días con presencia de clase 3, 2 o 1.
# - Peso de los animales: tope de días por animal (sorteo con semilla) y dejar fuera un animal cada vez.
#
# Misma estandarización que el principal (chl y profundidad), para que los β sean comparables; la distancia a costa
# se estandariza con sus propias filas. Siempre se exige chl (a) y profundidad no NaN (mismas celdas que el principal).
# IC por bootstrap de animales, B = 1000 como el principal (~1 h en total).
# Dejar uno fuera va sin bootstrap.
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/sensibilidades.R            # B = 1000
#   Rscript src/modelo/sensibilidades.R --B 20     # prueba rápida
#   Rscript src/modelo/sensibilidades.R --reusar   # rehace el informe con sensibilidades.csv ya guardado
# Salidas: docs/informes/sensibilidades.md y DATOS_DIR/processed/modelos/sensibilidades.csv

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

B_SENS <- if ("--B" %in% args) as.integer(args[which(args == "--B") + 1]) else 1000L
TOPE_DIAS <- 30L  # supuesto del autor: ~mediana de días por animal; recorta a los 5 que concentran el 73 %
INFORME_SENS <- file.path(dir_salida("informes"), "sensibilidades.md")

# cada sensibilidad: argumentos de cargar() y, si hace falta, un filtro sobre los datos ya estandarizados
SENS <- list(
  principal     = list(etq = "Principal (P5t_sp, p95_n10, chl a, profundidad)"),
  P5            = list(etq = "Escenario P5 (corta en suelta + `track_duration` + 3 días)", args = list(escenario = "P5")),
  P5t           = list(etq = "Escenario P5t (con los días parados de Kika)", args = list(escenario = "P5t")),
  p90_n10       = list(etq = "Fondo radio p90", args = list(conjunto = "p90_n10")),
  p99_n10       = list(etq = "Fondo radio p99", args = list(conjunto = "p99_n10")),
  p95_n5        = list(etq = "Fondo 5 puntos por día", args = list(conjunto = "p95_n5")),
  p95_n20       = list(etq = "Fondo 20 puntos por día", args = list(conjunto = "p95_n20")),
  chl_c         = list(etq = "Clorofila (c): L4 diario", args = list(col_chl = "chl_c")),
  dist_costa    = list(etq = "Distancia a costa en lugar de profundidad", args = list(col_prof = "dist_costa_km"),
                       esc_propia = "lprof"),
  clases_321    = list(etq = "Solo presencias de clase 3, 2 o 1", filtro = function(d) d[clase %in% c("3", "2", "1")]),
  tope_dias     = list(etq = sprintf("Tope de %d días por animal (sorteo)", TOPE_DIAS), filtro = function(d) {
    set.seed(SEMILLA)
    est <- unique(d[, .(animal, estrato)])[order(animal, estrato)]
    est <- est[, .(estrato = if (.N > TOPE_DIAS) sample(estrato, TOPE_DIAS) else estrato), by = animal]
    d[estrato %in% est$estrato]
  })
)

preparar_sens <- function(todo, s, esc_p) {
  esc <- esc_p
  if (!is.null(s$esc_propia)) esc[[s$esc_propia]] <- NULL
  x <- do.call(cargar, c(list(todo = todo, esc = esc), s$args))
  if (!is.null(s$filtro)) x$d <- s$filtro(x$d)
  x
}

ajuste_completo <- function(d, B) {
  fit <- ajustar_todo(d)
  bt <- if (B > 0) bootstrap(d, B) else NULL
  list(fit = fit, bt = bt)
}

resumir <- function(id, etq, d, r) {
  ic2 <- function(col) {
    if (is.null(r$bt)) return(c(NA, NA))
    ok <- r$bt[[sub("\\..*$", ".ok", col)]] == 1
    x <- r$bt[[col]][ok]; x <- x[is.finite(x)]
    if (length(x) < 10) c(NA, NA) else quantile(x, c(0.025, 0.975), names = FALSE)
  }
  p <- r$fit$principal; rf <- r$fit$referencia
  ic_c <- ic2("principal.beta.chl"); ic_p <- ic2("principal.beta.lprof"); ic_r <- ic2("referencia.beta.chl")
  data.table(id = id, sensibilidad = etq, animales = uniqueN(d$animal), estratos = uniqueN(d$estrato),
             fondo = sum(d$uso == 0), ok = p$ok,
             b_chl = p$beta["chl"], chl_inf = ic_c[1], chl_sup = ic_c[2],
             b_prof = p$beta["lprof"], prof_inf = ic_p[1], prof_sup = ic_p[2],
             sd_chl = p$sd["chl"], sd_prof = p$sd["lprof"],
             b_chl_ref = rf$beta["chl"], ref_inf = ic_r[1], ref_sup = ic_r[2],
             b2_chl = p$dp_beta["chl"], b2_prof = p$dp_beta["lprof"],
             replicas_ok = if (is.null(r$bt)) NA_integer_ else sum(r$bt$principal.ok == 1))
}

# ---------------------------------------------------------------- informe
escribir_sens <- function(res, loo, esc_p, dias) {
  icf <- function(a, b) ifelse(is.na(a), "—", sprintf("[%s; %s]", num(a), num(b)))
  marca <- function(a, b) ifelse(!is.na(a) & (a > 0 | b < 0), " *", "")
  pr <- res[id == "principal"]
  L <- c("# Sensibilidades del modelo de juveniles", "",
         "Generado por `src/modelo/sensibilidades.R` (usa las funciones de `modelo.R`). **No se edita a mano.**", "",
         paste0("Se cambia **una decisión cada vez** respecto al modelo principal (`docs/informes/modelo.md`) y se reajustan ",
                "el modelo de un paso (Muff et al. 2020), la referencia (solo clorofila) y los dos pasos. ",
                "β por 1 DE con la **estandarización del principal** (comparables entre filas), salvo la distancia a ",
                "costa, estandarizada con sus filas. Todas las variantes exigen clorofila (a) y profundidad no NaN, ",
                "así que usan las mismas celdas que el principal."),
         sprintf(paste0("IC: *bootstrap* de animales con **B = %s**, semilla `%d`%s. Un `*` marca los IC que no ",
                        "incluyen el 0."), ent(B_SENS), SEMILLA,
                 if (B_SENS < 1000) " (menos réplicas que el principal: orientativos, no citar)" else ""), "",
         "## 1. Coeficientes del modelo principal en cada variante", "",
         tabla(c("Sensibilidad", "Animales", "Animal-días", "β chl", "IC 95 %", "β prof.", "IC 95 %", "DE chl",
                 "DE prof.", "β chl (solo chl)", "IC 95 %", "β chl 2 pasos", "β prof. 2 pasos", "Réplicas OK"),
               lapply(seq_len(nrow(res)), function(i) with(res[i], c(
                 if (id == "principal") paste0("**", sensibilidad, "**") else sensibilidad, animales, ent(estratos),
                 paste0(num(b_chl), if (!ok) " (no conv.)" else ""), paste0(icf(chl_inf, chl_sup), marca(chl_inf, chl_sup)),
                 num(b_prof), paste0(icf(prof_inf, prof_sup), marca(prof_inf, prof_sup)), num(sd_chl), num(sd_prof),
                 num(b_chl_ref), paste0(icf(ref_inf, ref_sup), marca(ref_inf, ref_sup)), num(b2_chl), num(b2_prof),
                 ifelse(is.na(replicas_ok), "—", paste0(replicas_ok, "/", B_SENS))))),
               c("---", rep("---:", 13))), "",
         "En la fila de distancia a costa, «β prof.» es el β de log10 distancia a costa (por 1 DE de sus propias filas).", "")
  L <- c(L, "## 2. Dejar fuera un juvenil cada vez (sin bootstrap)", "",
         tabla(c("Animal fuera", "Sus días", "Animales", "β chl", "β prof.", "DE chl", "DE prof.", "β chl (solo chl)",
                 "Converge"),
               lapply(seq_len(nrow(loo)), function(i) with(loo[i], c(sprintf("`%s`", fuera), dias_fuera, animales,
                 num(b_chl), num(b_prof), num(sd_chl), num(sd_prof), num(b_chl_ref), if (ok) "sí" else "**no**")))), "",
         sprintf(paste0("Rango al dejar uno fuera: β chl de %s a %s (principal %s); β prof. de %s a %s (principal %s); ",
                        "β chl solo chl de %s a %s (principal %s)."),
                 num(min(loo$b_chl)), num(max(loo$b_chl)), num(pr$b_chl), num(min(loo$b_prof)), num(max(loo$b_prof)),
                 num(pr$b_prof), num(min(loo$b_chl_ref)), num(max(loo$b_chl_ref)), num(pr$b_chl_ref)), "")
  L <- c(L, "## 3. Notas", "",
         sprintf("- Tope de días: %d por animal, sorteados con la semilla `%d` (supuesto del autor). Antes del tope: %s.",
                 TOPE_DIAS, SEMILLA, paste(sprintf("%s %d", sub("_.*$", "", dias$animal), dias$N), collapse = ", ")),
         paste0("- Solo clases 3/2/1 es la única aproximación al error Argos que hay aquí: quita las posiciones con ",
                "más error (0, A, B) pero también días y animales. El análisis del error propiamente dicho ",
                "(simular desplazamientos según la clase y reajustar) está en `docs/informes/argos-imputacion.md`."),
         paste0("- Sin Yaiza no aplica: es adulta y no entra en el modelo de juveniles. El radio de P5t_sp es el de P5t ",
                "(ver nota de cierre)."),
         "- Datos por variante en `DATOS_DIR/processed/modelos/sensibilidades.csv`.", "")
  writeLines(enc2utf8(L), INFORME_SENS, useBytes = TRUE)
  message("informe: ", INFORME_SENS)
}

# ------------------------------------------------------------------- main
main_sens <- function() {
  todo <- leer_datos()
  esc_p <- cargar(todo)$esc
  if ("--reusar" %in% args) {  # mismos datos y semilla: solo cambia el texto del informe
    d <- cargar(todo)$d
    dias <- d[uso == 1, .N, by = animal][order(-N)]
    k <- fread(file.path(dir_datos(), "processed", "modelos", "sensibilidades.csv"))
    res <- k[id %in% names(SENS)]
    if (max(res$replicas_ok, na.rm = TRUE) != B_SENS)
      stop("sensibilidades.csv no se hizo con B = ", B_SENS, ": repite el ajuste sin --reusar")
    res[, sensibilidad := vapply(id, function(i) SENS[[i]]$etq, "")]
    loo <- k[!id %in% names(SENS)][, fuera := sub("^sin_", "", id)]
    loo[, dias_fuera := dias$N[match(fuera, dias$animal)]]
    stopifnot(nrow(res) == length(SENS), nrow(loo) == nrow(dias), !anyNA(loo$dias_fuera),
              all.equal(res[id == "principal", estratos], uniqueN(d$estrato)))
    return(escribir_sens(res, loo, esc_p, dias))
  }
  res <- list()
  for (id in names(SENS)) {
    s <- SENS[[id]]
    d <- preparar_sens(todo, s, esc_p)$d
    message(sprintf("== %s: %d animales, %d estratos", id, uniqueN(d$animal), uniqueN(d$estrato)))
    res[[id]] <- resumir(id, s$etq, d, ajuste_completo(d, B_SENS))
  }
  res <- rbindlist(res)
  d <- cargar(todo)$d
  dias <- d[uso == 1, .N, by = animal][order(-N)]
  loo <- rbindlist(lapply(dias$animal, function(a) {
    x <- d[animal != a]
    r <- ajustar_todo(x)
    data.table(fuera = a, dias_fuera = dias[animal == a, N], animales = uniqueN(x$animal), ok = r$principal$ok,
               b_chl = r$principal$beta["chl"], b_prof = r$principal$beta["lprof"], sd_chl = r$principal$sd["chl"],
               sd_prof = r$principal$sd["lprof"], b_chl_ref = r$referencia$beta["chl"])
  }))
  fwrite(rbind(res, loo[, .(id = paste0("sin_", fuera), sensibilidad = paste("Sin", fuera), animales,
                             ok, b_chl, b_prof, sd_chl, sd_prof, b_chl_ref)], fill = TRUE),
         file.path(dir_datos(), "processed", "modelos", "sensibilidades.csv"))
  escribir_sens(res, loo, esc_p, dias)
}

main_sens()
