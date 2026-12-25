# Modelo conjunto juveniles + adultos (solo VLIZ): escenario P5t_sp, fondo p95_n10, clorofila (a).
#
# - Dos versiones: sin hembras nidificantes (11 juveniles + Luna y Murcia) y con ellas (11 + 6 adultos).
# - Mismo método que src/modelo/modelo.R (Muff et al. 2020 [verificar]): Poisson con intercepto por estrato de varianza
#   fija y pendientes aleatorias por animal (chl y profundidad, independientes). El estadio es constante dentro de
#   cada estrato, así que su efecto principal lo absorbe el estrato: solo se estiman sus interacciones.
#     M0  chl + lprof                          (sin estadio, para comparar)
#     M1  chl + lprof + chl:adulto             (lo pedido: estadio × clorofila)
#     M2  chl + lprof + chl:adulto + lprof:adulto
#   `adulto` = 0/1; β de chl = pendiente de los juveniles; chl + chl:adulto = pendiente de los adultos.
# - Estandarización: la del modelo principal (filas de juveniles), para que el β de juveniles sea comparable.
# - IC: bootstrap de animales estratificado por estadio (se sortean juveniles entre juveniles y adultos entre
#   adultos), semilla 20261008. Sin p-valores.
# - Además: reparto de días por animal y estación, correlaciones entre covariables, correlación entre pendientes
#   aleatorias, clogit por animal y viabilidad de más covariables.
#
# No toca modelo.R ni sus salidas. Informe: docs/informes/modelo-conjunto.md (no se edita a mano).
# Salidas: DATOS_DIR/processed/modelos/conjunto_{coeficientes,bootstrap,clogit,estaciones}.csv
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/conjunto.R            # B = 1000
#   Rscript src/modelo/conjunto.R --B 20     # prueba rápida
#   Rscript src/modelo/conjunto.R --reusar   # rehace el informe con el bootstrap ya guardado

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

INFORME_CONJ <- file.path(dir_salida("informes"), "modelo-conjunto.md")
SALIDA <- file.path(dir_datos(), "processed", "modelos")
VERSIONES <- list(sin_nid = "Sin nidificantes (juveniles + Luna y Murcia)", con_nid = "Con nidificantes (juveniles + 6 adultos)")
MODELOS_C <- list(M0 = c("chl", "lprof"), M1 = c("chl", "lprof", "chl_ad"), M2 = c("chl", "lprof", "chl_ad", "lprof_ad"))
ETQ_M <- c(M0 = "M0: chl + prof. (sin estadio)", M1 = "M1: + chl × adulto", M2 = "M2: + chl × adulto + prof. × adulto")
ALEAT <- c("chl", "lprof")  # pendientes aleatorias por animal (solo los términos principales)
ESTACION <- c(`12` = "invierno", `1` = "invierno", `2` = "invierno", `3` = "primavera", `4` = "primavera",
              `5` = "primavera", `6` = "verano", `7` = "verano", `8` = "verano", `9` = "otoño", `10` = "otoño",
              `11` = "otoño")
ORDEN_EST <- c("primavera", "verano", "otoño", "invierno")
REUSAR <- "--reusar" %in% args  # rehacer el informe con conjunto_bootstrap_*.csv ya guardados

# ------------------------------------------------------------------ datos
cargar_conj <- function(todo, esc, con_nid) {
  d <- todo[escenario == ESCENARIO & grupo %in% c("juveniles", "adultos") & (uso == 1 | conjunto_fondo == CONJUNTO)]
  if (!con_nid) d <- d[!(hembra_nidificante %in% c(TRUE, "True", "TRUE"))]
  n0 <- d[, .(animales = uniqueN(animal), estratos = uniqueN(estrato)), by = grupo]
  d[, `:=`(chl = log10(chl_a), lprof = log10(prof_m))]
  d <- d[!is.na(chl) & !is.na(lprof)]
  ok <- d[, .(p = sum(uso == 1), f = sum(uso == 0)), by = estrato][p == 1 & f >= 1, estrato]
  d <- d[estrato %in% ok]
  for (v in names(esc)) set(d, j = v, value = (d[[v]] - esc[[v]][1]) / esc[[v]][2])
  d[, adulto := as.integer(grupo == "adultos")]
  d[, `:=`(chl_ad = chl * adulto, lprof_ad = lprof * adulto,
           estacion = factor(ESTACION[as.character(as.integer(substr(fecha, 6, 7)))], levels = ORDEN_EST),
           anio = substr(fecha, 1, 4), nid = hembra_nidificante %in% c(TRUE, "True", "TRUE"))]
  list(d = d, n0 = n0)
}

# ---------------------------------------------------------------- modelos
formula_conj <- function(vars, correl = FALSE) {
  re <- if (correl) "(0 + chl + lprof | animal)" else paste0("(0 + ", ALEAT, " | animal)", collapse = " + ")
  as.formula(paste("uso ~ -1 +", paste(vars, collapse = " + "), "+ (1 | estrato) +", re))
}

ajustar_conj <- function(d, vars, correl = FALSE) {
  nth <- if (correl) 3 else 2  # theta de la parte aleatoria por animal (2 DE + 1 correlación si correl)
  m <- tryCatch(suppressWarnings(glmmTMB(
    formula_conj(vars, correl), family = poisson, data = d,
    map = list(theta = factor(c(NA, seq_len(nth)))), start = list(theta = c(LOG_SD_ESTRATO, rep(0, nth))))),
    error = function(e) NULL)
  if (is.null(m)) return(list(ok = FALSE))
  vc <- VarCorr(m)$cond
  vc <- vc[names(vc) != "estrato"]
  sds <- unlist(lapply(vc, function(x) attr(x, "stddev")))
  names(sds) <- sub("^.*\\.", "", names(sds))
  cor_re <- if (correl) attr(vc[[1]], "correlation")[1, 2] else NA
  b <- fixef(m)$cond[vars]
  V <- vcov(m)$cond[vars, vars, drop = FALSE]
  list(ok = m$fit$convergence == 0 && isTRUE(m$sdr$pdHess), beta = b, V = V, sd = sds[ALEAT], cor_re = cor_re,
       aic = AIC(m), modelo = m)
}

# pendiente de los adultos (chl + chl_ad; prof. + prof_ad en M2) con su varianza de Wald
derivadas <- function(f) {
  out <- c()
  for (v in c("chl", "lprof")) {
    va <- paste0(v, "_ad")
    if (va %in% names(f$beta)) {
      out[paste0(v, "_adultos")] <- f$beta[v] + f$beta[va]
      out[paste0(v, "_adultos_se")] <- sqrt(f$V[v, v] + f$V[va, va] + 2 * f$V[v, va])
    }
  }
  out
}

ajustar_todos_conj <- function(d) {
  r <- list()
  for (nm in names(MODELOS_C)) {
    f <- ajustar_conj(d, MODELOS_C[[nm]])
    r[[nm]] <- if (f$ok) c(ok = 1, setNames(f$beta, paste0("beta.", names(f$beta))), setNames(f$sd, paste0("sd.", ALEAT)),
                           derivadas(f)) else c(ok = 0)
  }
  r
}

bootstrap_conj <- function(d, B) {
  set.seed(SEMILLA)
  juv <- unique(d[adulto == 0, animal]); adu <- unique(d[adulto == 1, animal])
  sorteos <- lapply(seq_len(B), function(b) c(sample(juv, length(juv), TRUE), sample(adu, length(adu), TRUE)))
  una <- function(animales) {
    r <- ajustar_todos_conj(remuestra(d, animales))
    unlist(lapply(names(r), function(nm) setNames(r[[nm]], paste0(nm, ".", names(r[[nm]])))))
  }
  cl <- makeCluster(max(1L, min(detectCores() - 2L, 10L)))
  on.exit(stopCluster(cl))
  clusterEvalQ(cl, suppressPackageStartupMessages({library(data.table); library(glmmTMB)}))
  clusterExport(cl, c("d", "ajustar_todos_conj", "ajustar_conj", "formula_conj", "derivadas", "remuestra", "MODELOS_C",
                      "ALEAT", "LOG_SD_ESTRATO"), envir = environment())
  t0 <- Sys.time()
  r <- parLapplyLB(cl, sorteos, una)
  message(sprintf("bootstrap: %d réplicas en %.1f min", B, as.numeric(difftime(Sys.time(), t0, units = "mins"))))
  todas <- unique(unlist(lapply(r, names)))
  res <- rbindlist(lapply(r, function(x) as.list(x[todas])), fill = TRUE)
  setnames(res, todas)
  res[, `:=`(replica = seq_len(.N), juv_distintos = sapply(sorteos, function(s) uniqueN(s[s %in% juv])),
             adu_distintos = sapply(sorteos, function(s) uniqueN(s[s %in% adu])))]
  res
}

# ------------------------------------------------------------ comprobaciones
correlaciones <- function(d) {
  glob <- d[, .(r = cor(chl, lprof)), by = .(estadio = ifelse(adulto == 1, "adultos", "juveniles"),
                                             conjunto = ifelse(uso == 1, "presencias", "fondo"))]
  dentro <- d[, if (.N >= 4 && sd(chl) > 0 && sd(lprof) > 0) .(r = cor(chl, lprof)), by = .(estrato, adulto)]
  dentro <- dentro[, .(r_mediana = median(r), estratos = .N), by = .(estadio = ifelse(adulto == 1, "adultos", "juveniles"))]
  list(glob = glob, dentro = dentro)
}

# --------------------------------------------------------------- informe
filas_coef <- function(fits, bt, ver) {
  out <- list()
  for (nm in names(MODELOS_C)) {
    f <- fits[[nm]]; ok <- bt[[paste0(nm, ".ok")]] == 1
    w <- confint(f$modelo, parm = MODELOS_C[[nm]], method = "wald")
    etq <- c(chl = "chl (juveniles)", lprof = "prof. (juveniles)", chl_ad = "chl × adulto (diferencia)",
             lprof_ad = "prof. × adulto (diferencia)")
    if (nm == "M0") etq[c("chl", "lprof")] <- c("chl (todos)", "prof. (todos)")
    for (v in MODELOS_C[[nm]]) out[[length(out) + 1]] <- c(ETQ_M[nm], etq[v], num(f$beta[v]),
      ic(bt[[paste0(nm, ".beta.", v)]][ok]), sprintf("[%s; %s]", num(w[v, 1]), num(w[v, 2])),
      if (v %in% ALEAT) num(f$sd[v]) else "—")
    dv <- derivadas(f)
    for (v in c("chl", "lprof")) if (isTRUE(!is.na(dv[paste0(v, "_adultos")]))) {
      b <- dv[paste0(v, "_adultos")]; s <- dv[paste0(v, "_adultos_se")]
      out[[length(out) + 1]] <- c(ETQ_M[nm], sprintf("**%s (adultos) = suma**", if (v == "chl") "chl" else "prof."),
        num(b), ic(bt[[paste0(nm, ".", v, "_adultos")]][ok]), sprintf("[%s; %s]", num(b - 1.96 * s), num(b + 1.96 * s)), "—")
    }
  }
  out
}

seccion_version <- function(ver, x) {
  d <- x$d; fits <- x$fits; bt <- x$bt; pa <- x$pa
  ani <- d[uso == 1, .(dias = .N, estadio = ifelse(adulto[1] == 1, if (nid[1]) "adulto (nidificante)" else "adulto",
                                                   "juvenil")), by = animal]
  okb <- sapply(names(MODELOS_C), function(nm) sum(bt[[paste0(nm, ".ok")]] == 1))
  na <- uniqueN(d[adulto == 1, animal])
  L <- c(sprintf("## %s", VERSIONES[[ver]]), "",
         sprintf("- %d animales (%d juveniles, %d adultos), %s animal-días (juveniles %s, adultos %s), %s puntos de fondo.",
                 uniqueN(d$animal), uniqueN(d[adulto == 0, animal]), na, ent(uniqueN(d$estrato)),
                 ent(uniqueN(d[adulto == 0, estrato])), ent(uniqueN(d[adulto == 1, estrato])), ent(sum(d$uso == 0))),
         sprintf("- Ajuste completo: %s. Réplicas que convergen (de %s): %s.",
                 paste(sprintf("%s %s", names(fits), ifelse(sapply(fits, `[[`, "ok"), "converge", "**NO converge**")), collapse = "; "),
                 ent(nrow(bt)), paste(sprintf("%s %s", names(okb), ent(okb)), collapse = ", ")),
         sprintf(paste0("- Adultos distintos por réplica (número: réplicas): %s. Con %d adultos, en el %s %% de las ",
                        "réplicas sale un solo adulto (repetido)%s."),
                 paste(sprintf("%d: %s", sort(unique(bt$adu_distintos)), table(bt$adu_distintos)), collapse = "; "), na,
                 num(100 * mean(bt$adu_distintos == 1), 0),
                 if (mean(bt$adu_distintos == 1) > 0.2) ": la parte de adultos del IC es poco más que «uno u otro animal»"
                 else sprintf("; la mediana de adultos distintos es %s de %d", median(bt$adu_distintos), na)), "",
         "β por 1 DE (estandarización del modelo principal de juveniles). En M1 y M2 la «suma» es la pendiente de los ",
         "adultos (juveniles + diferencia); su IC Wald sale de la covarianza de los dos coeficientes.", "",
         tabla(c("Modelo", "Término", "β", "IC 95 % bootstrap", "IC 95 % Wald (solo comparar)", "DE entre animales"),
               filas_coef(fits, bt, ver), c("---", "---", rep("---:", 4))), "",
         sprintf("AIC: %s (mismas filas; solo orientativo, la parte aleatoria es la misma).",
                 paste(sprintf("%s %s", names(fits), num(sapply(fits, `[[`, "aic"), 1)), collapse = ", ")), "")
  # clogit por animal
  pp <- dcast(pa, animal + estratos ~ var, value.var = c("beta", "se"))
  pp <- merge(pp, ani[, .(animal, estadio)], by = "animal")[order(estadio, -estratos)]
  fuera <- ani[!animal %in% pp$animal]
  L <- c(L, sprintf("Clogit por animal (≥ %d animal-días), misma estandarización:", MIN_ESTRATOS_CLOGIT), "",
         tabla(c("Animal", "Estadio", "Animal-días", "β chl", "EE chl", "β prof.", "EE prof."),
               lapply(seq_len(nrow(pp)), function(i) with(pp[i], c(sprintf("`%s`", animal), estadio, estratos,
                 num(beta_chl), num(se_chl), num(beta_lprof), num(se_lprof)))), c("---", "---", rep("---:", 5))), "",
         if (nrow(fuera)) sprintf("Sin clogit propio (menos de %d días): %s.", MIN_ESTRATOS_CLOGIT,
                                  paste(sprintf("`%s` (%d)", fuera$animal, fuera$dias), collapse = ", ")) else NULL, "")
  # animales con β extremo en su clogit: ¿separación casi perfecta?
  for (a in unique(pa[abs(beta) > 2, animal])) {
    z <- d[animal == a]
    rk <- z[, .(r_chl = rank(chl)[uso == 1], r_prof = rank(lprof)[uso == 1], n = .N), by = estrato]
    m <- clogit(uso ~ chl + lprof + strata(estrato), data = z)
    pres <- z[uso == 1]; fon <- z[uso == 0]
    L <- c(L, sprintf("**`%s`: ¿separación casi perfecta?**", a), "",
           sprintf(paste0("- %d animal-días = %d presencias (una por día) y %s puntos de fondo; estratos completos.",
                          " Periodo %s a %s."), uniqueN(z$estrato), nrow(pres), ent(nrow(fon)), min(z$fecha), max(z$fecha)),
           sprintf(paste0("- Clorofila (a) en presencias: mediana %s mg m⁻³ (P5–P95 %s–%s); en su fondo %s (%s–%s)."),
                   num(median(pres$chl_a), 3), num(quantile(pres$chl_a, .05), 3), num(quantile(pres$chl_a, .95), 3),
                   num(median(fon$chl_a), 3), num(quantile(fon$chl_a, .05), 3), num(quantile(fon$chl_a, .95), 3)),
           sprintf(paste0("- La presencia tiene la clorofila más baja de su estrato en %d de %d días (%s %%); está por debajo ",
                          "de la mediana del fondo en %d (%s %%). Con separación completa serían todos."),
                   sum(rk$r_chl == 1), nrow(rk), num(100 * mean(rk$r_chl == 1), 0),
                   sum(rk$r_chl < (rk$n + 1) / 2), num(100 * mean(rk$r_chl < (rk$n + 1) / 2), 0)),
           sprintf(paste0("- Clogit: β chl %s (EE %s), β prof. %s (EE %s), %d iteraciones, %s. Un EE finito y moderado y ",
                          "pocas iteraciones indican que **no hay separación completa**; si la hubiera, β y EE se irían ",
                          "a valores enormes. Es una evitación fuerte de la clorofila, plausible para una hembra que ",
                          "migra por aguas oligotróficas, pero con un solo animal [supuesto del autor]."),
                   num(coef(m)["chl"]), num(sqrt(vcov(m)["chl", "chl"])), num(coef(m)["lprof"]),
                   num(sqrt(vcov(m)["lprof", "lprof"])), m$iter, if (m$iter < 25) "converge" else "**sin converger**"), "")
  }
  # comprobaciones
  co <- x$cor; bl <- x$blup
  grandes <- unlist(lapply(fits, function(f) f$beta[abs(f$beta) > 2]))
  pa_g <- pa[abs(beta) > 2]
  L <- c(L, "**Comprobaciones**", "",
         sprintf("- Signos y tamaños: %s", if (length(grandes)) paste("**β fuera de [−2; 2]**:",
           paste(names(grandes), num(grandes), collapse = ", ")) else "todos los β del modelo están entre −2 y 2 por DE."),
         if (nrow(pa_g)) sprintf(paste0("- **Clogit por animal fuera de [−2; 2]**: %s. Es un animal suelto con EE propio; ",
                                        "en el modelo mixto queda encogido hacia la media."),
                                 paste(sprintf("`%s` %s %s (EE %s)", pa_g$animal, ifelse(pa_g$var == "chl", "chl", "prof."),
                                               num(pa_g$beta), num(pa_g$se)), collapse = "; ")) else NULL,
         sprintf("- Correlación chl–profundidad (log10, Pearson) en todas las filas: %s.",
                 paste(sprintf("%s %s %s", co$glob$estadio, co$glob$conjunto, num(co$glob$r)), collapse = "; ")),
         sprintf("- Dentro del animal-día (mediana por estrato): %s.",
                 paste(sprintf("%s %s (%s estratos)", co$dentro$estadio, num(co$dentro$r_mediana), ent(co$dentro$estratos)),
                       collapse = "; ")),
         sprintf(paste0("- Pendientes aleatorias de chl y profundidad (M1): el modelo las supone independientes. ",
                        "Correlación de sus predicciones por animal (BLUP) %s; de los β del clogit por animal %s; ",
                        "estimada con un modelo que la deja libre %s (%s). Con %d animales, cualquiera de las tres es muy imprecisa."),
                 num(bl$cor_blup), num(bl$cor_clogit), num(bl$cor_libre),
                 if (isTRUE(bl$ok_libre)) "converge" else "**no converge**: dato poco fiable", uniqueN(d$animal)), "")
  L
}

seccion_estaciones <- function(res) {
  d <- res$con_nid$d[uso == 1]
  t1 <- dcast(d[, .N, by = .(animal, estacion)], animal ~ estacion, value.var = "N", fill = 0, drop = FALSE)
  for (e in setdiff(ORDEN_EST, names(t1))) t1[, (e) := 0L]
  st <- d[, .(estadio = ifelse(adulto[1] == 1, if (nid[1]) "adulto (nid.)" else "adulto", "juvenil"),
              periodo = sprintf("%s a %s", min(fecha), max(fecha))), by = animal]
  t1 <- merge(st, t1, by = "animal")[order(estadio, animal)]
  t2 <- dcast(d[, .(estadio = ifelse(adulto == 1, ifelse(nid, "adultos nidificantes", "adultos no nidificantes"), "juveniles"),
                    estacion)][, .N, by = .(estadio, estacion)], estadio ~ estacion, value.var = "N", fill = 0, drop = FALSE)
  for (e in setdiff(ORDEN_EST, names(t2))) t2[, (e) := 0L]
  an <- dcast(d[, .(estadio = ifelse(adulto == 1, ifelse(nid, "adultos nidificantes", "adultos no nidificantes"), "juveniles"),
                    estacion, animal)][, .(n = uniqueN(animal)), by = .(estadio, estacion)], estadio ~ estacion, value.var = "n", fill = 0)
  for (e in setdiff(ORDEN_EST, names(an))) an[, (e) := 0L]
  fwrite(t1, file.path(SALIDA, "conjunto_estaciones.csv"))
  c("## Reparto por estación y por animal", "",
    "Estación por mes del animal-día (invierno = dic–feb, primavera = mar–may, verano = jun–ago, otoño = sep–nov). ",
    "Animal-días en el modelo (presencias con clorofila y profundidad).", "",
    tabla(c("Animal", "Estadio", "Periodo", ORDEN_EST), lapply(seq_len(nrow(t1)), function(i)
      c(sprintf("`%s`", t1$animal[i]), t1$estadio[i], t1$periodo[i], sapply(ORDEN_EST, function(e) t1[[e]][i])))),
    "", "Animal-días por estadio y estación (entre paréntesis, animales distintos):", "",
    tabla(c("Estadio", ORDEN_EST), lapply(seq_len(nrow(t2)), function(i) c(t2$estadio[i], sapply(ORDEN_EST, function(e)
      sprintf("%s (%s)", t2[[e]][i], an[estadio == t2$estadio[i]][[e]]))))), "",
    res$texto_estaciones, "")
}

texto_estaciones <- function(d) {
  p <- d[uso == 1]
  ad <- p[adulto == 1 & !nid, .N, by = .(animal, estacion)]
  juv_est <- p[adulto == 0, .(n = uniqueN(animal)), by = estacion]
  # cuota del animal que más pesa en cada estación de los adultos no nidificantes
  dom <- ad[, .(animal = sub("_.*", "", animal[which.max(N)]), N = max(N), tot = sum(N)), by = estacion]
  ver <- p[estacion == "verano", .(dias = .N, animales = uniqueN(animal)),
           by = .(g = ifelse(adulto == 1, ifelse(nid, "nidificantes", "adultos no nidificantes"), "juveniles"))]
  vtxt <- paste(sprintf("%s %d días (%d animales)", ver$g, ver$dias, ver$animales), collapse = ", ")
  c(sprintf(paste0("- **Sin nidificantes**, los adultos son Luna y Murcia: %s. Cada adulto cubre solo una o dos estaciones ",
                   "seguidas de un único año. Juveniles en esas estaciones: %s."),
            paste(sprintf("%s %s (%d días)", sub("_.*", "", ad$animal), ad$estacion, ad$N), collapse = ", "),
            paste(sprintf("%s %d", juv_est[estacion %in% ad$estacion, estacion],
                          juv_est[estacion %in% ad$estacion, n]), collapse = ", ")),
    sprintf(paste0("- **¿Se separan estadio y estación?** En los juveniles hay variación entre estaciones, pero en los ",
                   "adultos estación y animal son casi lo mismo: %s. Un término estadio × estación tendría uno o dos ",
                   "animales por celda y se confundiría con sus pendientes propias. **No se pueden separar**: la ",
                   "interacción chl × adulto mezcla estadio, estación y animal, y debe leerse como «estos 2 (o 6) ",
                   "adultos frente a los juveniles», no como un efecto del estadio."),
            paste(sprintf("«adulto en %s» es sobre todo %s (%d de %d días)", dom$estacion, dom$animal, dom$N, dom$tot),
                  collapse = "; ")),
    sprintf(paste0("- Con nidificantes, en verano hay %s: el verano de los adultos es la posnidificación, así que ",
                   "estadio, fase reproductiva y estación vuelven a ir juntos."), vtxt))
}

seccion_viabilidad <- function(res) {
  n <- function(v, w) uniqueN(res[[v]]$d[if (w == "juv") adulto == 0 else TRUE, animal])
  c("## Viabilidad de más covariables (sin ajustar)", "",
    paste0("Criterio (supuesto del autor, regla práctica de modelos mixtos [verificar]): una varianza entre grupos ",
           "necesita al menos ~5–6 grupos y se estima mal por debajo de ~10; cada pendiente aleatoria pide una varianza ",
           "propia, y cada efecto fijo de un término que cambia entre animales se apoya en el número de animales, no en ",
           "el de filas (miles de filas no compensan pocos animales)."), "",
    tabla(c("Conjunto", "Animales", "Adultos", "Qué admite", "Qué no"), list(
      c("Solo juveniles", n("sin_nid", "juv"), 0,
        "2 covariables con pendiente aleatoria (como ahora); una 3.ª (p. ej. temperatura) solo como efecto fijo o con pendiente aleatoria si converge; término cuadrático de chl sin pendiente aleatoria propia",
        "Más de 3 pendientes aleatorias; correlación entre pendientes; interacciones con el animal"),
      c("Juveniles + Luna y Murcia", n("sin_nid", "todo"), 2,
        "Lo mismo que solo juveniles; la interacción chl × adulto se puede escribir, pero la informan 2 animales",
        "Varianza propia de los adultos; estadio × estación; prof. × adulto con alguna garantía"),
      c("Juveniles + 6 adultos", n("con_nid", "todo"), 6,
        "Una interacción con el estadio (chl × adulto); 2–3 covariables con pendiente aleatoria común",
        "Varianzas distintas por estadio (6 adultos); separar nidificantes de no nidificantes (4 + 2); estación")), c("---", rep("---:", 2), "---", "---")),
    "",
    paste0("Lectura: pasar de 11 a 13 animales no da más información sobre los adultos (2 animales); pasar a 17 añade 4 ",
           "hembras posnidificación que miden otra cosa (fase reproductiva). Con cualquiera de los tres conjuntos, el ",
           "límite real son unas 2–3 covariables con pendiente aleatoria y como mucho una interacción con el estadio."),
    "")
}

escribir_informe_conj <- function(res, B, esc) {
  L <- c("# Modelo conjunto: juveniles + adultos (VLIZ)", "",
         "Generado por `src/modelo/conjunto.R` (usa las funciones de `modelo.R`, que no cambia). **No se edita a mano.**",
         "Sin p-valores. Lo que no se ha comprobado en una fuente va marcado **[verificar]**; las decisiones propias, **supuesto del autor**.", "",
         "## Diseño", "",
         sprintf("- Escenario **%s**, fondo **`%s`**, clorofila (a). Solo VLIZ (Creta no entra: ver `docs/datos.md`).",
                 ESCENARIO, CONJUNTO),
         paste0("- Método del modelo principal (Muff et al. 2020 [verificar]): Poisson con intercepto por animal-día de ",
                "varianza fija (10^6) y pendientes aleatorias de chl y profundidad por animal, independientes."),
         paste0("- **El estadio no tiene efecto principal estimable**: es el mismo para la presencia y su fondo del mismo ",
                "día, así que lo absorbe el intercepto del estrato (como el α). Solo entran sus interacciones (`adulto` = 0/1)."),
         paste0("- Modelos: ", paste(ETQ_M, collapse = "; "), ". En M1/M2 el β de chl es la pendiente de los juveniles ",
                "y la «diferencia» es lo que cambia en los adultos."),
         sprintf(paste0("- Estandarización del modelo principal (filas de juveniles): chl media %s, DE %s; profundidad ",
                        "media %s, DE %s. Así el β de juveniles se compara directamente con `docs/informes/modelo.md`."),
                 num(esc$chl[1], 3), num(esc$chl[2], 3), num(esc$lprof[1], 3), num(esc$lprof[2], 3)),
         sprintf(paste0("- La varianza de las pendientes aleatorias es **común** a juveniles y adultos (supuesto del autor: ",
                        "con 2 o 6 adultos no se puede estimar una propia).")),
         sprintf(paste0("- IC: *bootstrap* de animales **estratificado por estadio**, B = %s, semilla `%d` (juveniles ",
                        "entre juveniles, adultos entre adultos: cada réplica conserva la composición)."), ent(B), SEMILLA),
         "- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.", "")
  for (v in names(VERSIONES)) L <- c(L, seccion_version(v, res[[v]]))
  L <- c(L, seccion_estaciones(res), seccion_viabilidad(res), res$lectura, "",
         "## Reproducibilidad", "",
         sprintf("- R %s.%s, glmmTMB %s. Salidas en `DATOS_DIR/processed/modelos/conjunto_*.csv`.", R.version$major,
                 R.version$minor, packageDescription("glmmTMB")$Version), "")
  writeLines(enc2utf8(L), INFORME_CONJ, useBytes = TRUE)
  message("informe: ", INFORME_CONJ)
}

# β de la clorofila del modelo principal, de coeficientes.csv (modelo.R tiene que haberse ejecutado antes)
beta_solo_juveniles <- function() {
  k <- fread(file.path(SALIDA, "coeficientes.csv"))
  k[modelo == "principal" & var == "chl", beta_1paso]
}

lectura_conj <- function(res) {
  g <- function(v, nm, t) res[[v]]$fits[[nm]]$beta[t]
  solo_juv <- beta_solo_juveniles()
  d1 <- function(v) derivadas(res[[v]]$fits$M1)
  ok <- function(v, nm) res[[v]]$bt[[paste0(nm, ".ok")]] == 1
  icb <- function(v, nm, col) ic(res[[v]]$bt[[paste0(nm, ".", col)]][ok(v, nm)])
  c("## Lectura", "",
    sprintf(paste0("- **Juveniles dentro del conjunto (M1)**: β chl %s %s sin nidificantes y %s %s con ellas, frente a ",
                   "%s en el modelo solo de juveniles. %s"),
            num(g("sin_nid", "M1", "chl")), icb("sin_nid", "M1", "beta.chl"), num(g("con_nid", "M1", "chl")),
            icb("con_nid", "M1", "beta.chl"), num(solo_juv),
            if (max(abs(c(g("sin_nid", "M1", "chl"), g("con_nid", "M1", "chl")) - solo_juv)) < 0.1)
              "Compartir varianza y profundidad con los adultos apenas mueve la pendiente de los juveniles." else
              "**La pendiente de los juveniles cambia al compartir modelo con los adultos**: hay que mirar por qué."),
    sprintf(paste0("- **Sin término de estadio (M0)** el β de la clorofila baja a %s (sin nidificantes) y %s (con ellas): ",
                   "mezclar adultos con pendiente negativa diluye la de los juveniles. Por eso no tiene sentido un modelo ",
                   "conjunto sin interacción."), num(g("sin_nid", "M0", "chl")), num(g("con_nid", "M0", "chl"))),
    sprintf(paste0("- **Adultos (M1, suma)**: β chl %s %s sin nidificantes; %s %s con ellas. Sin nidificantes es ",
                   "la media de Luna y Murcia, no la de «los adultos»."),
            num(d1("sin_nid")["chl_adultos"]), icb("sin_nid", "M1", "chl_adultos"),
            num(d1("con_nid")["chl_adultos"]), icb("con_nid", "M1", "chl_adultos")),
    paste0("- **Interacción chl × adulto**: es la diferencia entre unos pocos animales concretos y los juveniles. Por ",
           "lo visto en el reparto por estación, no se puede atribuir al estadio: estadio, estación, fase reproductiva ",
           "y animal van juntos."),
    "- Conclusión práctica: el modelo conjunto sirve como descripción y como comprobación de que la pendiente de los juveniles es estable, no para afirmar nada sobre los adultos.")
}

# ------------------------------------------------------------------- main
main_conj <- function() {
  todo <- leer_datos()
  esc <- cargar(todo)$esc  # estandarización del principal
  res <- list()
  for (v in names(VERSIONES)) {
    x <- cargar_conj(todo, esc, con_nid = v == "con_nid")
    d <- x$d
    message(sprintf("%s: %d animales, %d estratos, %d filas", v, uniqueN(d$animal), uniqueN(d$estrato), nrow(d)))
    x$fits <- lapply(MODELOS_C, function(vars) ajustar_conj(d, vars))
    for (nm in names(x$fits)) message(nm, ": ", paste(names(x$fits[[nm]]$beta), num(x$fits[[nm]]$beta, 3), collapse = ", "),
                                      "; ok ", x$fits[[nm]]$ok)
    x$pa <- clogit_animal(d, c("chl", "lprof"))
    x$cor <- correlaciones(d)
    re <- ranef(x$fits$M1$modelo)$cond$animal
    lib <- ajustar_conj(d, MODELOS_C$M1, correl = TRUE)
    pw <- dcast(x$pa, animal ~ var, value.var = "beta")
    x$blup <- list(cor_blup = cor(re$chl, re$lprof), cor_clogit = cor(pw$chl, pw$lprof),
                   cor_libre = if (isTRUE(lib$ok) || !is.null(lib$cor_re)) lib$cor_re else NA, ok_libre = lib$ok)
    f_bt <- file.path(SALIDA, sprintf("conjunto_bootstrap_%s.csv", v))
    if (REUSAR && file.exists(f_bt)) {  # solo rehace el informe con el bootstrap guardado (mismos datos y semilla)
      x$bt <- fread(f_bt)
      B <- nrow(x$bt)
    } else {
      x$bt <- bootstrap_conj(d, B)
      fwrite(x$bt, f_bt)
    }
    res[[v]] <- x
  }
  fwrite(rbindlist(lapply(names(res), function(v) rbindlist(lapply(names(MODELOS_C), function(nm) {
    f <- res[[v]]$fits[[nm]]
    data.table(version = v, modelo = nm, termino = names(f$beta), beta = f$beta, se = sqrt(diag(f$V)), aic = f$aic)
  })))), file.path(SALIDA, "conjunto_coeficientes.csv"))
  fwrite(rbindlist(lapply(names(res), function(v) res[[v]]$pa[, version := v])), file.path(SALIDA, "conjunto_clogit.csv"))
  res$texto_estaciones <- texto_estaciones(res$con_nid$d)
  res$lectura <- lectura_conj(res)
  escribir_informe_conj(res, B, esc)
}

main_conj()
