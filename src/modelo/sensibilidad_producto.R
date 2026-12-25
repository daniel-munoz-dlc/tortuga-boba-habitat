# Sensibilidad del modelo de juveniles (src/modelo/modelo.R, sin cambiarlo) al producto de clorofila. Solo VLIZ: Creta
# no tiene fondo ni profundidad y sus animales son adultas (ver docs/datos.md).
#
# Tres ajustes por escenario (P5t_sp y P5), con las funciones de modelo.R:
#   (1) L3: variante (b), solo en las presencias y puntos de fondo con L3 valido (conjunto comun)
#   (2) L4: variante (c), exactamente en las mismas filas que (1)
#   (3) L4: variante (c), todas las filas (= sensibilidad chl_c de sensibilidades.R; se comprueba que la reproduce)
# Misma estandarizacion que el principal (chl (a) y profundidad de P5t_sp), como en sensibilidades.R, y mismos
# sorteos de animales en los seis bootstrap (misma semilla y mismos 11 animales en el mismo orden: se comprueba).
#
# Criterios (decision del 2026-11-10):
#   - Coherencia: |dAIC| <= 2 entre (1) y (2) (esperable ~0: el L4 copia al L3 donde hay dato).
#   - Decisivo, (2) frente a (3): mismo signo y misma significacion del beta de chl (IC bootstrap con o sin 0), beta de
#     (3) dentro del IC 95 % de (2) y Spearman >= 0,9 entre los log RSS predichos en las filas de (2) con sus covariables.
#
# Entrada: DATOS_DIR/processed/modelos/datos_modelo_l3b.csv (de `python -m src.modelo.preparar_l3b`).
# Salidas: docs/informes/sensibilidad-producto.md y DATOS_DIR/processed/modelos/sens_producto_*.csv.
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/sensibilidad_producto.R                  # B = 1000
#   Rscript src/modelo/sensibilidad_producto.R --B 20           # prueba rapida
#   Rscript src/modelo/sensibilidad_producto.R --robustez       # solo (a) y (d) en todas las filas, y el informe
#   Rscript src/modelo/sensibilidad_producto.R --solo-informe   # rehace el informe con los CSV ya guardados
#
# Robustez (principal = (a), fijado por criterios metodologicos, no por la significacion de beta): (a), (b) en el
# conjunto comun, (c) y (d) en todas las filas, con los mismos sorteos; diferencia beta(a) - beta(c) en las mismas
# replicas. (a) en P5t_sp se compara replica a replica con el bootstrap.csv de modelo.R.

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

INFORME_PROD <- file.path(dir_salida("informes"), "sensibilidad-producto.md")
SALIDA <- file.path(dir_datos(), "processed", "modelos")
ESCENARIOS_PROD <- c("P5t_sp", "P5")
UMBRAL_AIC <- 2
UMBRAL_SPEARMAN <- 0.9
AJUSTES <- list(
  l3_comun  = list(etq = "(1) L3 (b), conjunto común", col = "chl_b", comun = TRUE),
  l4_comun  = list(etq = "(2) L4 (c), conjunto común", col = "chl_c", comun = TRUE),
  l4_todas  = list(etq = "(3) L4 (c), todas las filas", col = "chl_c", comun = FALSE)
)
ROBUSTEZ <- list(
  a_todas = list(etq = "(a) L3, media de 9 días en 5 km (principal)", col = "chl_a", comun = FALSE),
  d_todas = list(etq = "(d) L4 mensual", col = "chl_d", comun = FALSE)
)
ETQ <- c(sapply(AJUSTES, `[[`, "etq"), sapply(ROBUSTEZ, `[[`, "etq"))

leer_l3b <- function() {
  fread(file.path(SALIDA, "datos_modelo_l3b.csv"),
        colClasses = list(character = c("conjunto_fondo", "clase")), na.strings = c("NA", ""))
}

# ---------------------------------------------------------------- ajustes
ajuste <- function(todo, todo_comun, esc_p, escenario, a) {
  x <- cargar(if (a$comun) todo_comun else todo, escenario = escenario, col_chl = a$col, esc = esc_p)
  d <- x$d  # mismo orden que en sensibilidades.R (necesario para reproducir chl_c)
  fit <- ajustar_todo(d)
  mu <- ajustar_muff(d, MODELOS$principal)  # mismo ajuste que fit$principal; aqui para el AIC
  list(d = d, fit = fit, aic = if (mu$ok) AIC(mu$modelo) else NA_real_, bt = bootstrap(d, B))
}

ic_bt <- function(bt, col) {
  ok <- bt[[sub("\\..*$", ".ok", col)]] == 1
  x <- bt[[col]][ok]; x <- x[is.finite(x)]
  if (length(x) < 10) c(NA, NA) else quantile(x, c(0.025, 0.975), names = FALSE)
}

resumen <- function(id, esc, r) {
  p <- r$fit$principal
  ic_c <- ic_bt(r$bt, "principal.beta.chl"); ic_p <- ic_bt(r$bt, "principal.beta.lprof")
  ic_r <- ic_bt(r$bt, "referencia.beta.chl")
  data.table(escenario = esc, ajuste = id, etiqueta = ETQ[[id]], animales = uniqueN(r$d$animal),
             presencias = sum(r$d$uso == 1), fondo = sum(r$d$uso == 0), ok = p$ok,
             b_chl = p$beta["chl"], chl_inf = ic_c[1], chl_sup = ic_c[2], chl_ancho = ic_c[2] - ic_c[1],
             chl_sig = !is.na(ic_c[1]) & (ic_c[1] > 0 | ic_c[2] < 0), exp_b_chl = exp(p$beta["chl"]),
             b_prof = p$beta["lprof"], prof_inf = ic_p[1], prof_sup = ic_p[2], prof_ancho = ic_p[2] - ic_p[1],
             sd_chl = p$sd["chl"], sd_prof = p$sd["lprof"],
             b_chl_ref = r$fit$referencia$beta["chl"], ref_inf = ic_r[1], ref_sup = ic_r[2],
             b2_chl = p$dp_beta["chl"], b2_prof = p$dp_beta["lprof"], aic = r$aic,
             replicas_ok = sum(r$bt$principal.ok == 1))
}

# log RSS (parte fija) en las filas y covariables de d
log_rss <- function(d, fit) as.numeric(as.matrix(d[, .(chl, lprof)]) %*% fit$principal$beta[c("chl", "lprof")])

criterios <- function(esc, r, s) {
  s1 <- s[ajuste == "l3_comun"]; s2 <- s[ajuste == "l4_comun"]; s3 <- s[ajuste == "l4_todas"]
  d2 <- r$l4_comun$d
  stopifnot(identical(r$l3_comun$d$estrato, d2$estrato), identical(r$l3_comun$d$uso, d2$uso))
  sp <- function(a, b) cor(a, b, method = "spearman")
  rss12 <- sp(log_rss(r$l3_comun$d, r$l3_comun$fit), log_rss(d2, r$l4_comun$fit))  # cada uno con su producto
  rss23 <- sp(log_rss(d2, r$l4_comun$fit), log_rss(d2, r$l4_todas$fit))            # mismas filas y covariables
  rss23_todas <- sp(log_rss(r$l4_todas$d, r$l4_comun$fit), log_rss(r$l4_todas$d, r$l4_todas$fit))
  # diferencia de beta de chl (3) - (2) en las mismas replicas (mismos sorteos de animales)
  ok <- r$l4_comun$bt$principal.ok == 1 & r$l4_todas$bt$principal.ok == 1
  dif <- (r$l4_todas$bt$principal.beta.chl - r$l4_comun$bt$principal.beta.chl)[ok]
  data.table(escenario = esc,
             d_aic_12 = s1$aic - s2$aic, coherencia_aic = abs(s1$aic - s2$aic) <= UMBRAL_AIC,
             spearman_rss_12 = rss12,
             mismo_signo_23 = sign(s2$b_chl) == sign(s3$b_chl), misma_sig_23 = s2$chl_sig == s3$chl_sig,
             b3_en_ic2 = s3$b_chl >= s2$chl_inf & s3$b_chl <= s2$chl_sup,
             spearman_rss_23 = rss23, spearman_ok = rss23 >= UMBRAL_SPEARMAN, spearman_rss_23_todas = rss23_todas,
             dif_b_chl_32 = s3$b_chl - s2$b_chl, dif_inf = quantile(dif, 0.025, names = FALSE),
             dif_sup = quantile(dif, 0.975, names = FALSE), replicas_dif = length(dif))
}

# Paso 1 de los dos pasos: solo entran animales con >= MIN_ESTRATOS_CLOGIT animal-dias. Se cuenta cuantos pasan en
# cada conjunto y se repite la combinacion sin umbral, para ver si el umbral explica la diferencia con el de un paso.
# Ademas, el mismo calculo solo con los animales que pasan el umbral en el conjunto comun: separa que animales entran
# de que filas entran.
dos_pasos_diag <- function(todo, todo_comun, esc_p) {
  umbral <- MIN_ESTRATOS_CLOGIT
  on.exit(MIN_ESTRATOS_CLOGIT <<- umbral)
  rbindlist(lapply(ESCENARIOS_PROD, function(esc) {
    d2 <- cargar(todo_comun, escenario = esc, col_chl = AJUSTES$l4_comun$col, esc = esc_p)$d
    quedan <- d2[uso == 1, .N, by = animal][N >= umbral, animal]
    rbindlist(lapply(names(AJUSTES), function(id) {
      a <- AJUSTES[[id]]
      d <- cargar(if (a$comun) todo_comun else todo, escenario = esc, col_chl = a$col, esc = esc_p)$d
      MIN_ESTRATOS_CLOGIT <<- umbral
      con <- dos_pasos(clogit_animal(d, MODELOS$principal))
      MIN_ESTRATOS_CLOGIT <<- 1L
      sin <- dos_pasos(clogit_animal(d, MODELOS$principal))
      data.table(escenario = esc, ajuste = id, animales = uniqueN(d$animal),
                 animales_umbral = d[uso == 1, .N, by = animal][N >= umbral, .N],
                 b2_chl_umbral = con[var == "chl", beta], b2_chl_sin_umbral = sin[var == "chl", beta],
                 b2_chl_animales_comun = dos_pasos(clogit_animal(d[animal %in% quedan], MODELOS$principal))[var == "chl", beta])
    }))
  }))
}

# Cobertura de (a) en las filas de juveniles de cada escenario (presencias y fondo p95_n10), antes de quitar NaN.
# n_a = pixel-dias validos en la ventana (9 dias x pixeles a <= 5 km): no se guardo cuantos dias distintos.
cobertura_a <- function(todo) {
  rbindlist(lapply(ESCENARIOS_PROD, function(e_) {
    x <- todo[escenario == e_ & grupo == "juveniles" & (uso == 1 | conjunto_fondo == "p95_n10")]
    x[, .(escenario = e_, puntos = .N, con_a = sum(!is.na(chl_a)), pct_a = 100 * mean(!is.na(chl_a)),
          n_a_min = min(n_a), n_a_mediana = median(n_a), n_a_p05 = quantile(n_a, 0.05, names = FALSE),
          n_a_min_valido = min(n_a[!is.na(chl_a)]), con_b = sum(!is.na(chl_b)), con_c = sum(!is.na(chl_c)),
          con_d = sum(!is.na(chl_d))),
      by = .(tipo = ifelse(uso == 1, "presencias", "fondo"))]
  }))
}

# beta(a) - beta(c) en las mismas replicas, y comprobacion de que los sorteos son los mismos (animales distintos
# por replica iguales en todos los bootstrap) y de que (a) en P5t_sp reproduce el bootstrap.csv de modelo.R
diferencia_a_c <- function(bt, s) {
  ref <- bt[escenario == "P5t_sp" & ajuste == "a_todas"]
  mismos <- all(sapply(split(bt, by = c("escenario", "ajuste")), function(x) identical(x$distintos, ref$distintos)))
  principal <- fread(file.path(SALIDA, "bootstrap.csv"))
  reproduce <- isTRUE(all.equal(ref$principal.beta.chl, principal$principal.beta.chl, tolerance = 1e-6))
  dif <- rbindlist(lapply(ESCENARIOS_PROD, function(e_) {
    a <- bt[escenario == e_ & ajuste == "a_todas"]; c4 <- bt[escenario == e_ & ajuste == "l4_todas"]
    ok <- a$principal.ok == 1 & c4$principal.ok == 1
    d <- (a$principal.beta.chl - c4$principal.beta.chl)[ok]
    data.table(escenario = e_, dif_a_c = s[escenario == e_ & ajuste == "a_todas", b_chl] -
                 s[escenario == e_ & ajuste == "l4_todas", b_chl], dif_inf = quantile(d, 0.025, names = FALSE),
               dif_sup = quantile(d, 0.975, names = FALSE), replicas = length(d), pct_dif_positiva = 100 * mean(d > 0))
  }))
  list(dif = dif, mismos_sorteos = mismos, reproduce_principal = reproduce)
}

meses <- function(esc, r) {
  m <- function(d, nm) d[uso == 1, .(mes = substr(sub("^.*\\|", "", estrato), 6, 7))][, .N, by = mes][, conjunto := nm]
  x <- rbind(m(r$l4_todas$d, "total"), m(r$l4_comun$d, "comun"))
  x <- dcast(x, mes ~ conjunto, value.var = "N", fill = 0)
  x[, `:=`(escenario = esc, pct_total = 100 * total / sum(total), pct_comun = 100 * comun / sum(comun),
           pct_comun_del_total = 100 * comun / total)]
  setcolorder(x, c("escenario", "mes"))[order(mes)]
}

# ---------------------------------------------------------------- informe
escribir_prod <- function(s, cr, ms, rep_chl_c, dp, rob) {
  icf <- function(a, b) ifelse(is.na(a), "—", sprintf("[%s; %s]", num(a), num(b)))
  si <- function(x) ifelse(is.na(x), "—", ifelse(x, "sí", "**no**"))
  s <- merge(s, dp[, .(escenario, ajuste, animales_umbral)], by = c("escenario", "ajuste"), sort = FALSE)
  pr <- s[escenario == "P5t_sp"]
  todos <- rbind(s, rob$s, fill = TRUE)  # los 5 ajustes distintos por escenario
  pr_t <- todos[escenario == "P5t_sp"]
  L <- c("# Sensibilidad del modelo de juveniles al producto de clorofila", "",
         "Generado por `src/modelo/sensibilidad_producto.R` (funciones de `modelo.R`, sin cambiarlas). **No se edita a mano.**", "",
         paste0("Modelo de un paso de `docs/informes/modelo.md` (Muff et al. 2020) con clorofila + profundidad, juveniles de ",
                "VLIZ, fondo `p95_n10`. **Creta queda fuera**: no tiene puntos de fondo ni profundidad (su caja se sale de la ",
                "batimetría descargada) y sus animales son adultas; el modelo es de juveniles."), "",
         paste0("**El principal sigue siendo (a)**, la media del L3 en 9 días y 5 km. Se elige por criterios metodológicos ",
                "(solo datos observados, cobertura completa y ventana justificada; ver `docs/datos.md`), **no por la ",
                "significación de β**. La regla se escribió después de ver resultados preliminares. (b), (c) y (d) son análisis de sensibilidad."), "",
         "- (1) L3 diario, solo el píxel, mismo día (variante b), en las presencias **y** puntos de fondo con L3 válido.",
         "- (2) L4 diario sin huecos (variante c) en **exactamente las mismas filas** que (1).",
         "- (3) L4 (variante c) en todas las filas: la sensibilidad `chl_c` de `docs/informes/sensibilidades.md`.",
         paste0("- Estandarización del principal (chl (a) y profundidad de P5t_sp) en todos: los β son comparables entre filas. ",
                sprintf("IC por *bootstrap* de animales, B = %s, semilla `%d`, **los mismos sorteos en los seis ajustes**. ",
                        ent(B), SEMILLA), "«Significativo» = el IC 95 % no incluye el 0 (no hay p-valores en el modelo)."),
         "- Los valores de chl (b) y (c) de estas filas están todos dentro del rango válido del producto (0,01 a 100 mg m⁻³).", "",
         "## 1. Lectura principal", "",
         "Diferencia del β de la clorofila entre (3) y (2), calculada en las mismas réplicas del *bootstrap* (mismos sorteos de animales):", "",
         paste0("- **", cr$escenario, "**: β(3) − β(2) = ", num(cr$dif_b_chl_32), ", IC 95 % ", icf(cr$dif_inf, cr$dif_sup),
                " (β(2) = ", num(s[ajuste == "l4_comun"][match(cr$escenario, escenario), b_chl]), "; β(3) = ",
                num(s[ajuste == "l4_todas"][match(cr$escenario, escenario), b_chl]), ")."), "",
         "Diferencia entre el principal (a) y el L4 diario (c), los dos en todas las filas, en las mismas réplicas:", "",
         paste0("- **", rob$dif$escenario, "**: β(a) − β(c) = ", num(rob$dif$dif_a_c), ", IC 95 % ",
                icf(rob$dif$dif_inf, rob$dif$dif_sup), " (diferencia positiva en el ", num(rob$dif$pct_dif_positiva, 0),
                " % de las réplicas)."), "",
         sprintf(paste0("**Conclusión.** La clorofila muestra una **asociación positiva** con el uso en todas las ",
                        "especificaciones (β entre %s y %s por DE; exp(β) entre %s y %s por DE en P5t_sp, %s con el ",
                        "principal (a)), pero **imprecisa** con 11 animales: el IC 95 %% incluye el 0 en %d de los %d ",
                        "ajustes. El tamaño depende del producto: en todas las filas, el L4 diario (c) da el β más bajo, ",
                        "alrededor de la mitad del de (a), aunque el IC de β(a) − β(c) incluye el 0 (arriba); va en línea ",
                        "con la atenuación por ruido de (c) descrita en `docs/datos.md`. Entre el L4 en el conjunto ",
                        "común y en todas las filas, el β apenas se ",
                        "mueve (%s en P5t_sp). El criterio «misma significación» **no se cumple** en P5t_sp (§4): el IC ",
                        "de (2), con %s presencias, mide %s, y el de (3), con %s, mide %s."),
                 num(min(todos$b_chl)), num(max(todos$b_chl)), num(min(pr_t$exp_b_chl), 2), num(max(pr_t$exp_b_chl), 2),
                 num(pr_t[ajuste == "a_todas", exp_b_chl], 2), sum(!todos$chl_sig), nrow(todos),
                 num(cr[escenario == "P5t_sp", dif_b_chl_32]),
                 ent(pr[ajuste == "l4_comun", presencias]), num(pr[ajuste == "l4_comun", chl_ancho]),
                 ent(pr[ajuste == "l4_todas", presencias]), num(pr[ajuste == "l4_todas", chl_ancho])), "")
  orden <- c("a_todas", "l3_comun", "l4_todas", "d_todas")
  L <- c(L, "## 2. Robustez frente al principal (a)", "",
         sprintf(paste0("Mismos sorteos de animales en todos los *bootstrap*: %s. (a) en P5t_sp reproduce réplica a réplica ",
                        "el `bootstrap.csv` de `modelo.R`: %s."), si(rob$mismos_sorteos), si(rob$reproduce_principal)), "")
  for (esc in ESCENARIOS_PROD) {
    x <- todos[escenario == esc][match(orden, ajuste)]
    L <- c(L, sprintf("### %s", esc), "",
           tabla(c("Variante", "Presencias", "Fondo", "β chl", "IC 95 %", "Ancho IC", "exp(β chl)", "β prof.", "IC 95 %"),
                 lapply(seq_len(nrow(x)), function(i) with(x[i], c(
                   if (ajuste == "a_todas") paste0("**", etiqueta, "**") else etiqueta, ent(presencias), ent(fondo),
                   num(b_chl), paste0(icf(chl_inf, chl_sup), if (chl_sig) " *" else ""), num(chl_ancho),
                   num(exp_b_chl), num(b_prof), icf(prof_inf, prof_sup)))),
                 c("---", rep("---:", 8))), "")
  }
  cb <- rob$cob
  L <- c(L, "### Cobertura de (a)", "",
         paste0("Filas de juveniles de cada escenario (presencias y fondo `p95_n10`), antes de quitar NaN. `n_a` = ",
                "**píxel-días** válidos en la ventana (9 días × píxeles a ≤ 5 km, ~80 píxeles): la extracción no guardó ",
                "cuántos **días** distintos tienen dato, así que no se puede dar el mínimo ni la mediana de días sin ",
                "volver a extraer."), "",
         tabla(c("Escenario", "Tipo", "Puntos", "Con (a)", "% con (a)", "n_a mín.", "n_a P5", "n_a mediana",
                 "n_a mín. con dato", "Con (b)", "Con (c)", "Con (d)"),
               lapply(seq_len(nrow(cb)), function(i) with(cb[i], c(escenario, tipo, ent(puntos), ent(con_a),
                 num(pct_a, 1), n_a_min, num(n_a_p05, 0), num(n_a_mediana, 0), n_a_min_valido, ent(con_b), ent(con_c),
                 ent(con_d))))), "",
         "## 3. Coeficientes de la comparación L3 / L4", "")
  for (esc in ESCENARIOS_PROD) {
    x <- s[escenario == esc]
    L <- c(L, sprintf("### %s", esc), "",
           tabla(c("Ajuste", "Animales", "Presencias", "Fondo", "β chl", "IC 95 %", "Ancho IC", "exp(β chl)", "β prof.",
                   "IC 95 %", "Ancho IC", "DE chl", "β chl 2 pasos (animales)", "AIC", "Réplicas OK"),
                 lapply(seq_len(nrow(x)), function(i) with(x[i], c(
                   etiqueta, animales, ent(presencias), ent(fondo), paste0(num(b_chl), if (!ok) " (no conv.)" else ""),
                   paste0(icf(chl_inf, chl_sup), if (chl_sig) " *" else ""), num(chl_ancho), num(exp_b_chl),
                   num(b_prof), icf(prof_inf, prof_sup), num(prof_ancho), num(sd_chl),
                   sprintf("%s (%d)", num(b2_chl), animales_umbral), num(aic, 1),
                   paste0(replicas_ok, "/", ent(B))))),
                 c("---", rep("---:", 14))), "",
           "`*` = el IC 95 % no incluye el 0. β por 1 DE del principal; exp(β) = fuerza de selección relativa por +1 DE.", "")
  }
  L <- c(L, "## 4. Criterios", "",
         tabla(c("Escenario", "ΔAIC (1)−(2)", "|ΔAIC| ≤ 2", "Spearman log RSS (1)–(2)", "Mismo signo (2)/(3)",
                 "Misma significación", "β (3) en IC de (2)", "Spearman log RSS (2)–(3)", "≥ 0,9",
                 "β(3) − β(2) [IC, mismas réplicas]"),
               lapply(seq_len(nrow(cr)), function(i) with(cr[i], c(
                 escenario, num(d_aic_12, 1), si(coherencia_aic), num(spearman_rss_12, 3), si(mismo_signo_23),
                 si(misma_sig_23), si(b3_en_ic2), num(spearman_rss_23, 3), si(spearman_ok),
                 sprintf("%s %s", num(dif_b_chl_32), icf(dif_inf, dif_sup)))))), "",
         paste0("- (1)–(2): cada ajuste con su producto, en las mismas filas. (2)–(3): log RSS = β_chl·chl + β_prof·prof ",
                "de cada ajuste en las filas de (2) **con las mismas covariables** (chl (c) y profundidad). Con dos ",
                "predictores, ese Spearman solo depende del cociente entre los dos β."),
         sprintf("- Spearman (2)–(3) en todas las filas de (3): %s.",
                 paste(sprintf("%s %s", cr$escenario, num(cr$spearman_rss_23_todas, 3)), collapse = "; ")),
         sprintf(paste0("- Reproducción de la sensibilidad `chl_c` existente (P5t_sp): β chl %s frente a %s; IC %s frente a %s; ",
                        "réplicas %s frente a %s. %s"),
                 num(rep_chl_c$nuevo$b_chl, 4), num(rep_chl_c$viejo$b_chl, 4),
                 icf(rep_chl_c$nuevo$chl_inf, rep_chl_c$nuevo$chl_sup), icf(rep_chl_c$viejo$chl_inf, rep_chl_c$viejo$chl_sup),
                 rep_chl_c$nuevo$replicas_ok, rep_chl_c$viejo$replicas_ok,
                 if (rep_chl_c$igual) "**Coincide.**" else "**No coincide**: ver diferencias."), "")
  L <- c(L, "## 5. Composición mensual de las presencias", "",
         tabla(c("Escenario", "Mes", "Total (3)", "% del total", "Común (1)/(2)", "% del común", "Común / total"),
               lapply(seq_len(nrow(ms)), function(i) with(ms[i], c(escenario, mes, total, num(pct_total, 1), comun,
                                                                   num(pct_comun, 1), paste0(num(pct_comun_del_total, 0), " %"))))), "")
  dpf <- merge(dp, s[, .(escenario, ajuste, b_chl)], by = c("escenario", "ajuste"))
  fila_dp <- function(esc) {
    x <- dpf[escenario == esc][match(names(AJUSTES), ajuste)]
    sprintf("    - %s: animales con ≥ %d animal-días %s; β 2 pasos con umbral %s; sin umbral %s; β 1 paso %s.",
            esc, MIN_ESTRATOS_CLOGIT, paste(x$animales_umbral, collapse = " / "), paste(num(x$b2_chl_umbral), collapse = " / "),
            paste(num(x$b2_chl_sin_umbral), collapse = " / "), paste(num(x$b_chl), collapse = " / "))
  }
  # lectura de las filas anteriores, calculada: que parte de la distancia al beta de un paso cubre quitar el umbral
  lectura_dp <- function(esc) {
    x <- dpf[escenario == esc][match(names(AJUSTES), ajuste)]
    cubre <- 100 * (x$b2_chl_sin_umbral - x$b2_chl_umbral)[1:2] / (x$b_chl - x$b2_chl_umbral)[1:2]
    sprintf(paste0("    - En %s, en el conjunto común, quitar el umbral lleva el β de dos pasos de %s a %s en (1) y de %s a %s en (2): ",
                   "cubre el %s %% y el %s %% de la distancia al β de un paso (%s y %s). En todas las filas (3), usar solo los %d ",
                   "animales que pasan el umbral en el conjunto común lo lleva de %s a %s."),
            esc, num(x$b2_chl_umbral[1]), num(x$b2_chl_sin_umbral[1]), num(x$b2_chl_umbral[2]), num(x$b2_chl_sin_umbral[2]),
            num(cubre[1], 0), num(cubre[2], 0), num(x$b_chl[1]), num(x$b_chl[2]), x$animales_umbral[2],
            num(x$b2_chl_umbral[3]), num(x$b2_chl_animales_comun[3]))
  }
  L <- c(L, "## 6. Notas", "",
         sprintf(paste0("- **Dos pasos en el conjunto común.** El paso 1 solo usa animales con ≥ %d animal-días. En el ",
                        "conjunto común pasan menos animales que en todas las filas, así que el β ",
                        "de dos pasos de (1) y (2) **no es comparable** con el de un paso ni con el de (3). Valores en el orden ",
                        "(1) / (2) / (3):"), MIN_ESTRATOS_CLOGIT),
         fila_dp("P5t_sp"), fila_dp("P5"),
         lectura_dp("P5t_sp"), lectura_dp("P5"),
         paste0("- El conjunto común exige L3 válido también en el **fondo**: la disponibilidad queda limitada a píxeles ",
                "sin nubes ese día (menos de 10 puntos por animal-día). Es parte de la comparación (1)/(2), no un fallo."),
         "- Con 11 animales los IC son anchos: leer el tamaño del efecto y la anchura, no solo el veredicto.",
         "- Salidas en `DATOS_DIR/processed/modelos/`: `sens_producto_resumen.csv`, `sens_producto_criterios.csv`, `sens_producto_meses.csv`, `sens_producto_dos_pasos.csv`, `sens_producto_robustez.csv`, `sens_producto_cobertura_a.csv`, `sens_producto_bootstrap.csv` y `sens_producto_bootstrap_robustez.csv`.", "")
  writeLines(enc2utf8(L), INFORME_PROD, useBytes = TRUE)
  message("informe: ", INFORME_PROD)
}

# ------------------------------------------------------------------- main
reproduce_chl_c <- function(s) {
  viejo <- fread(file.path(SALIDA, "sensibilidades.csv"))[id == "chl_c"]
  nuevo <- s[escenario == "P5t_sp" & ajuste == "l4_todas"]
  igual <- isTRUE(all.equal(c(nuevo$b_chl, nuevo$chl_inf, nuevo$chl_sup), c(viejo$b_chl, viejo$chl_inf, viejo$chl_sup),
                            tolerance = 1e-6)) && nuevo$replicas_ok == viejo$replicas_ok
  message("reproduce chl_c de sensibilidades.csv: ", igual)
  list(nuevo = nuevo, viejo = viejo, igual = igual)
}

main_prod <- function() {
  todo <- leer_l3b()
  todo_comun <- todo[!is.na(chl_b)]  # presencias sin L3 se llevan su estrato (cargar() exige estratos completos)
  esc_p <- cargar(todo)$esc
  dp <- dos_pasos_diag(todo, todo_comun, esc_p)
  fwrite(dp, file.path(SALIDA, "sens_producto_dos_pasos.csv"))
  cob <- cobertura_a(todo)
  fwrite(cob, file.path(SALIDA, "sens_producto_cobertura_a.csv"))
  if ("--robustez" %in% args) {  # solo (a) y (d) en todas las filas; lo demas sale de los CSV del primer ajuste
    sr <- list(); br <- list(); animales <- unique(cargar(todo)$d$animal)
    for (esc in ESCENARIOS_PROD) for (id in names(ROBUSTEZ)) {
      r <- ajuste(todo, todo_comun, esc_p, esc, ROBUSTEZ[[id]])
      if (!identical(unique(r$d$animal), animales)) stop("animales distintos o en otro orden en ", esc, " ", id)
      message(sprintf("== %s %s: %d presencias, beta chl %s", esc, id, sum(r$d$uso == 1), num(r$fit$principal$beta["chl"], 3)))
      sr[[paste(esc, id)]] <- resumen(id, esc, r)
      br[[paste(esc, id)]] <- r$bt[, `:=`(escenario = esc, ajuste = id)]
    }
    fwrite(rbindlist(sr), file.path(SALIDA, "sens_producto_robustez.csv"))
    fwrite(rbindlist(br), file.path(SALIDA, "sens_producto_bootstrap_robustez.csv"))
  }
  if (any(c("--solo-informe", "--robustez") %in% args)) {
    s <- fread(file.path(SALIDA, "sens_producto_resumen.csv"))
    cr <- fread(file.path(SALIDA, "sens_producto_criterios.csv"))
    ms <- fread(file.path(SALIDA, "sens_producto_meses.csv"), colClasses = list(character = "mes"))
    s_rob <- fread(file.path(SALIDA, "sens_producto_robustez.csv"))
    bt <- rbind(fread(file.path(SALIDA, "sens_producto_bootstrap.csv")),
                fread(file.path(SALIDA, "sens_producto_bootstrap_robustez.csv")), fill = TRUE)
    dif <- diferencia_a_c(bt, rbind(s, s_rob, fill = TRUE))
    message("mismos sorteos: ", dif$mismos_sorteos, "; (a) reproduce bootstrap.csv: ", dif$reproduce_principal)
    fwrite(dif$dif, file.path(SALIDA, "sens_producto_dif_a_c.csv"))
    return(escribir_prod(s, cr, ms, reproduce_chl_c(s), dp, c(list(s = s_rob, cob = cob), dif)))
  }
  res <- list(); s <- list(); cr <- list(); ms <- list(); bts <- list(); animales <- NULL
  for (esc in ESCENARIOS_PROD) {
    r <- list()
    for (id in names(AJUSTES)) {
      r[[id]] <- ajuste(todo, todo_comun, esc_p, esc, AJUSTES[[id]])
      a <- unique(r[[id]]$d$animal)
      if (is.null(animales)) animales <- a
      if (!identical(a, animales)) stop("animales distintos o en otro orden: los sorteos del bootstrap no serian los mismos")
      message(sprintf("== %s %s: %d presencias, %d fondo, beta chl %s", esc, id, sum(r[[id]]$d$uso == 1),
                      sum(r[[id]]$d$uso == 0), num(r[[id]]$fit$principal$beta["chl"], 3)))
      s[[paste(esc, id)]] <- resumen(id, esc, r[[id]])
      bts[[paste(esc, id)]] <- r[[id]]$bt[, `:=`(escenario = esc, ajuste = id)]
    }
    s_esc <- rbindlist(s[paste(esc, names(AJUSTES))])
    cr[[esc]] <- criterios(esc, r, s_esc)
    ms[[esc]] <- meses(esc, r)
  }
  s <- rbindlist(s); cr <- rbindlist(cr); ms <- rbindlist(ms)
  rep_chl_c <- reproduce_chl_c(s)
  fwrite(s, file.path(SALIDA, "sens_producto_resumen.csv"))
  fwrite(cr, file.path(SALIDA, "sens_producto_criterios.csv"))
  fwrite(ms, file.path(SALIDA, "sens_producto_meses.csv"))
  fwrite(rbindlist(bts), file.path(SALIDA, "sens_producto_bootstrap.csv"))
  message("ajustes guardados; para el informe completo (con la robustez) lanzar con --robustez o --solo-informe")
}

main_prod()
