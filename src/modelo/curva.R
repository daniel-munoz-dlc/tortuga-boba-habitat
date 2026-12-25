# Efecto en curva de la clorofila y correlación libre entre pendientes aleatorias (juveniles; conjunto como extra).
#
# - Curva: uso ~ chl + chl² + lprof, con chl = log10 chl (a) estandarizado con el principal (centrado: media 0, DE 1)
#   y chl² = su cuadrado. Pendientes aleatorias por animal solo en chl (lineal) y lprof, independientes. Se presenta
#   la curva de selección relativa log RSS(chl) = β1·z + β2·z² frente a z = 0 (media geométrica de la clorofila) y
#   su banda por bootstrap de animales (B_CURVA réplicas, percentiles punto a punto). Los coeficientes sueltos no
#   se interpretan.
# - Lineal frente a curva: AIC en las mismas filas (misma parte aleatoria) y forma de las dos curvas.
# - Correlación libre: el lineal principal con (0 + chl + lprof | animal) en lugar de dos pendientes independientes,
#   con bootstrap B (los mismos sorteos que modelo.R, para comparar réplica a réplica con bootstrap.csv). Si converge,
#   también la curva con correlación libre.
# - Conjunto (13 y 17 animales, conjunto.R): curva de los juveniles con chl × adulto lineal; sin bootstrap.
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/curva.R                 # B = 1000 (correlación libre), B_CURVA = 200
#   Rscript src/modelo/curva.R --B 20 --Bc 10  # prueba
# Salidas: docs/informes/modelo-curva.md, figures/curva/*.png y DATOS_DIR/processed/modelos/curva_*.csv

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

B_CURVA <- if ("--Bc" %in% args) as.integer(args[which(args == "--Bc") + 1]) else 200L
INFORME_CURVA <- file.path(dir_salida("informes"), "modelo-curva.md")
FIG <- file.path(dir_salida("figuras"), "curva")
SALIDA <- file.path(dir_datos(), "processed", "modelos")
# modelo -> fijos, pendientes aleatorias, correlación libre
MOD <- list(
  lineal       = list(f = c("chl", "lprof"), a = c("chl", "lprof"), cor = FALSE),
  lineal_cor   = list(f = c("chl", "lprof"), a = c("chl", "lprof"), cor = TRUE),
  curva        = list(f = c("chl", "chl2", "lprof"), a = c("chl", "lprof"), cor = FALSE),
  curva_cor    = list(f = c("chl", "chl2", "lprof"), a = c("chl", "lprof"), cor = TRUE))
ETQ <- c(lineal = "Lineal, pendientes independientes (principal)", lineal_cor = "Lineal, correlación libre",
         curva = "Curva, pendientes independientes", curva_cor = "Curva, correlación libre")

# ---------------------------------------------------------------- ajuste
ajustar_g <- function(d, s) {
  re <- if (s$cor) sprintf("(0 + %s | animal)", paste(s$a, collapse = " + ")) else paste0("(0 + ", s$a, " | animal)", collapse = " + ")
  f <- as.formula(paste("uso ~ -1 +", paste(s$f, collapse = " + "), "+ (1 | estrato) +", re))
  nth <- if (s$cor) length(s$a) * (length(s$a) + 1) / 2 else length(s$a)
  m <- tryCatch(suppressWarnings(glmmTMB(f, family = poisson, data = d, map = list(theta = factor(c(NA, seq_len(nth)))),
                                         start = list(theta = c(LOG_SD_ESTRATO, rep(0, nth))))), error = function(e) NULL)
  if (is.null(m)) return(list(ok = FALSE))
  vc <- VarCorr(m)$cond; vc <- vc[names(vc) != "estrato"]
  sds <- unlist(lapply(vc, function(z) attr(z, "stddev"))); names(sds) <- sub("^.*\\.", "", names(sds))
  rho <- if (s$cor) attr(vc[[1]], "correlation")[1, 2] else NA_real_
  b <- fixef(m)$cond[s$f]
  list(ok = m$fit$convergence == 0 && isTRUE(m$sdr$pdHess), beta = b, V = vcov(m)$cond[s$f, s$f, drop = FALSE],
       sd = sds[s$a], rho = rho, aic = AIC(m), modelo = m)
}

lrss <- function(b, z) b["chl"] * z + (if ("chl2" %in% names(b)) b["chl2"] * z^2 else 0)

# ------------------------------------------------------------------ datos
con_chl2 <- function(d) d[, chl2 := chl^2]

datos_conj <- function(todo, esc, con_nid) {
  d <- todo[escenario == ESCENARIO & grupo %in% c("juveniles", "adultos") & (uso == 1 | conjunto_fondo == CONJUNTO)]
  if (!con_nid) d <- d[!(hembra_nidificante %in% c(TRUE, "True", "TRUE"))]
  d[, `:=`(chl = log10(chl_a), lprof = log10(prof_m))]
  d <- d[!is.na(chl) & !is.na(lprof)]
  ok <- d[, .(p = sum(uso == 1), f = sum(uso == 0)), by = estrato][p == 1 & f >= 1, estrato]
  d <- d[estrato %in% ok]
  for (v in names(esc)) set(d, j = v, value = (d[[v]] - esc[[v]][1]) / esc[[v]][2])
  d[, adulto := as.integer(grupo == "adultos")][, chl_ad := chl * adulto]
  con_chl2(d[, .(animal, estrato, uso, chl, lprof, adulto, chl_ad)])
}

# -------------------------------------------------------------- bootstrap
boot_g <- function(d, sorteos, nombres) {
  una <- function(animales) {
    x <- remuestra(d, animales)
    unlist(lapply(nombres, function(nm) {
      r <- ajustar_g(x, MOD[[nm]])
      if (!isTRUE(r$ok)) return(setNames(c(0, rep(NA, length(MOD[[nm]]$f) + length(MOD[[nm]]$a) + 1)),
                                         paste0(nm, ".", c("ok", paste0("beta.", MOD[[nm]]$f), paste0("sd.", MOD[[nm]]$a), "rho"))))
      setNames(c(1, r$beta, r$sd, r$rho), paste0(nm, ".", c("ok", paste0("beta.", MOD[[nm]]$f), paste0("sd.", MOD[[nm]]$a), "rho")))
    }))
  }
  cl <- makeCluster(max(1L, min(detectCores() - 2L, 10L)))
  on.exit(stopCluster(cl))
  clusterEvalQ(cl, suppressPackageStartupMessages({library(data.table); library(glmmTMB)}))
  clusterExport(cl, c("d", "nombres", "ajustar_g", "remuestra", "MOD", "LOG_SD_ESTRATO"), envir = environment())
  t0 <- Sys.time()
  r <- parLapplyLB(cl, sorteos, una)
  message(sprintf("bootstrap (%s): %d réplicas en %.1f min", paste(nombres, collapse = ", "), length(sorteos),
                  as.numeric(difftime(Sys.time(), t0, units = "mins"))))
  as.data.table(do.call(rbind, r))
}

# ---------------------------------------------------------------- figura
figura <- function(grid, curvas, pres_z, esc, ruta) {
  png(ruta, width = 1800, height = 1200, res = 220)
  on.exit(dev.off())
  par(mar = c(4.5, 4.8, 1.5, 1), family = "sans", las = 1, bty = "l", col.axis = "grey25", col.lab = "grey15")
  x <- grid$chl_mg
  rng <- range(unlist(lapply(curvas, function(k) c(k$inf, k$sup))), na.rm = TRUE)
  plot(x, curvas$curva$est, log = "x", type = "n", ylim = rng, xlab = "Clorofila-a (mg m⁻³, escala log)",
       ylab = "log RSS frente a la media geométrica")
  abline(h = 0, col = "grey75", lwd = 1)
  cols <- c(lineal = "#2a6fdb", curva = "#d1495b")
  for (nm in names(cols)) {
    k <- curvas[[nm]]
    polygon(c(x, rev(x)), c(k$inf, rev(k$sup)), col = adjustcolor(cols[nm], 0.15), border = NA)
    lines(x, k$est, col = cols[nm], lwd = 2.4)
  }
  rug(10^(pres_z * esc$chl[2] + esc$chl[1]), col = adjustcolor("grey20", 0.35), ticksize = 0.025)
  legend("topleft", bty = "n", lwd = 2.4, col = cols, cex = 0.85,
         legend = c(sprintf("Lineal (banda: bootstrap B = %d)", ncol(curvas$lineal$reps)),
                    sprintf("Lineal + cuadrado (banda: bootstrap B = %d)", ncol(curvas$curva$reps))))
  mtext("Marcas abajo: clorofila de las presencias", side = 1, line = 3.4, adj = 1, cex = 0.7, col = "grey40")
}

# --------------------------------------------------------------- informe
escribir_curva <- function(ctx) {
  f <- ctx$fits; bt <- ctx$bt; bc <- ctx$bc; esc <- ctx$esc; g <- ctx$grid; cv <- ctx$curvas
  okb <- function(tab, nm) tab[[paste0(nm, ".ok")]] == 1
  daic <- f$curva$aic - f$lineal$aic
  # vértice de la parábola, si la hay
  b <- f$curva$beta
  zv <- -b["chl"] / (2 * b["chl2"])
  chl_v <- 10^(zv * esc$chl[2] + esc$chl[1])
  dentro <- zv >= min(g$z) && zv <= max(g$z)
  zb <- -bc$curva.beta.chl / (2 * bc$curva.beta.chl2)
  forma <- if (b["chl2"] < 0) "cóncava (sube y luego baja: un óptimo)" else "convexa (baja y luego sube, o crece cada vez más)"
  sel <- c(1, round(nrow(g) / 4), round(nrow(g) / 2), round(3 * nrow(g) / 4), nrow(g))
  L <- c("# Clorofila en curva y correlación entre pendientes: juveniles", "",
         "Generado por `src/modelo/curva.R` (usa las funciones de `modelo.R`, que no cambia). **No se edita a mano.** Sin p-valores.", "",
         "## 1. Diseño", "",
         "- Mismo modelo, datos y estandarización que `docs/informes/modelo.md` (juveniles, P5t_sp, p95_n10, chl (a) + profundidad; 11 animales, 617 animal-días).",
         paste0("- **Curva**: `uso ~ -1 + chl + chl² + lprof + (1 | estrato) + (0 + chl | animal) + (0 + lprof | animal)`. ",
                "`chl` es log10 chl (a) centrado y estandarizado (media 0, DE 1); `chl²` es su cuadrado (al estar centrado, ",
                sprintf("se correlaciona poco con el lineal: r = %s en todas las filas). ", num(ctx$r_chl2)),
                "La pendiente aleatoria va **solo en el término lineal**."),
         sprintf(paste0("- Se presenta la **curva de selección relativa**: log RSS(z) = β₁z + β₂z², frente a la media ",
                        "geométrica de la clorofila (z = 0, %s mg m⁻³). Es el efecto medio de la población (pendiente ",
                        "aleatoria = 0). Rango: P1–P99 de la clorofila de todas las filas (%s a %s mg m⁻³)."),
                 num(10^esc$chl[1], 3), num(min(g$chl_mg), 3), num(max(g$chl_mg), 3)),
         sprintf(paste0("- **Banda**: *bootstrap* de animales con **B = %d** réplicas (los primeros %d sorteos de `modelo.R`, ",
                        "semilla `%d`), percentiles 2,5 y 97,5 punto a punto. B menor que el principal porque solo hace falta ",
                        "una banda orientativa; con %d réplicas los percentiles extremos tienen un error de Monte Carlo de ",
                        "aproximadamente ±0,05 en log RSS (supuesto del autor)."), ncol(cv$curva$reps), ncol(cv$curva$reps),
                 SEMILLA, ncol(cv$curva$reps)),
         "- **No se interpretan los coeficientes sueltos** (β₁ y β₂ dependen el uno del otro): solo la curva y el AIC.",
         "- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.", "",
         "## 2. Curva frente a lineal", "",
         sprintf("![Curva de selección relativa de la clorofila](figuras/curva/%s)", basename(ctx$fig)), "",
         tabla(c("Clorofila (mg m⁻³)", "log RSS lineal", "IC 95 % bootstrap", "log RSS curva", "IC 95 % bootstrap"),
               lapply(sel, function(i) c(num(g$chl_mg[i], 3), num(cv$lineal$est[i]), sprintf("[%s; %s]", num(cv$lineal$inf[i]), num(cv$lineal$sup[i])),
                                         num(cv$curva$est[i]), sprintf("[%s; %s]", num(cv$curva$inf[i]), num(cv$curva$sup[i]))))), "",
         sprintf(paste0("- **AIC**: lineal %s; curva %s (ΔAIC = %s; un parámetro más). %s"),
                 num(f$lineal$aic, 1), num(f$curva$aic, 1), num(daic, 1),
                 if (daic > -2) "La curva **no mejora** el ajuste de forma apreciable (ΔAIC > −2): el término cuadrático no compensa su parámetro." else
                   "La curva mejora el AIC en más de 2 puntos: hay indicio de forma no lineal, que debe confirmarse con la banda."),
         sprintf(paste0("- **Forma**: %s. Vértice en %s mg m⁻³, %s del rango de datos; en las réplicas, el vértice cae ",
                        "dentro del rango en el %s %% de las que convergen. %s"),
                 forma, num(chl_v, 3), if (dentro) "dentro" else "fuera",
                 num(100 * mean(zb >= min(g$z) & zb <= max(g$z), na.rm = TRUE), 0),
                 if (all(cv$curva$inf <= cv$lineal$sup & cv$lineal$inf <= cv$curva$sup))
                   "Las bandas de las dos curvas se solapan en todo el rango: con 11 animales no se puede distinguir una forma de la otra." else
                   sprintf("Las bandas no se solapan en %d de %d puntos de la rejilla: mirar dónde.",
                           sum(!(cv$curva$inf <= cv$lineal$sup & cv$lineal$inf <= cv$curva$sup)), nrow(g))),
         sprintf(paste0("- **Profundidad en la curva**: β %s (lineal: %s): meter el cuadrado no cambia el control por profundidad."),
                 num(f$curva$beta["lprof"]), num(f$lineal$beta["lprof"])),
         sprintf("- Convergencia: curva %s; réplicas de la curva que convergen %s de %s.",
                 if (f$curva$ok) "converge" else "**no converge**", ent(sum(okb(bc, "curva"))), ent(nrow(bc))), "")
  # correlación libre
  ok0 <- ctx$orig$principal.ok == 1
  okc <- okb(bt, "lineal_cor") & ok0
  fila <- function(v) {
    nm <- if (v == "chl") "chl" else "lprof"
    c(NOMBRES[v], num(f$lineal$beta[v]), ic(ctx$orig[[paste0("principal.beta.", v)]][ok0]),
      ic(ctx$orig[[paste0("principal.beta.", v)]][okc]),
      num(f$lineal_cor$beta[v]), ic(bt[[paste0("lineal_cor.beta.", v)]][okc]),
      sprintf("%s %s", num(median((bt[[paste0("lineal_cor.beta.", v)]] - ctx$orig[[paste0("principal.beta.", v)]])[okc])),
              ic((bt[[paste0("lineal_cor.beta.", v)]] - ctx$orig[[paste0("principal.beta.", v)]])[okc])),
      num(f$lineal$sd[v]), num(f$lineal_cor$sd[v]))
  }
  ancho <- function(x) unname(diff(quantile(x, c(.025, .975), na.rm = TRUE)))
  rat <- sapply(c("chl", "lprof"), function(v) ancho(bt[[paste0("lineal_cor.beta.", v)]][okc]) / ancho(ctx$orig[[paste0("principal.beta.", v)]][okc]))
  rho_b <- bt$lineal_cor.rho[okc]
  L <- c(L, "## 3. Lineal con correlación libre entre pendientes", "",
         sprintf(paste0("`(0 + chl + lprof | animal)` en lugar de `(0 + chl | animal) + (0 + lprof | animal)`: una DE por pendiente ",
                        "y su correlación. *Bootstrap* B = %s con **los mismos sorteos** que `modelo.R`: la diferencia se calcula ",
                        "réplica a réplica frente a `bootstrap.csv`. Convergen %s de %s (y en el principal %s)."),
                 ent(nrow(bt)), ent(sum(okb(bt, "lineal_cor"))), ent(nrow(bt)), ent(sum(ok0))), "",
         tabla(c("Predictor", "β independientes", "IC 95 % bootstrap (todas)", "IC 95 % bootstrap (mismas réplicas)",
                 "β correlación libre", "IC 95 % bootstrap", "Diferencia réplica a réplica: mediana [IC 95 %]",
                 "DE entre animales (indep.)", "DE entre animales (corr.)"),
               list(fila("chl"), fila("lprof"))), "",
         sprintf(paste0("- **Cuidado con la convergencia**: con correlación libre solo convergen %s de %s réplicas (en las ",
                        "demás la Hessiana no es definida positiva: con ~7 animales distintos por réplica, dos DE y una ",
                        "correlación son demasiados parámetros). Su IC sale de una **selección** de réplicas, así que la ",
                        "comparación justa es con el IC del modelo independiente en esas mismas réplicas (cuarta columna)."),
                 ent(sum(okc)), ent(nrow(bt))),
         sprintf(paste0("- Correlación estimada entre las pendientes de clorofila y profundidad: **%s**; en el bootstrap %s ",
                        "(mediana %s). Réplicas con |ρ| > 0,99 (en el borde): %s de %s."),
                 num(f$lineal_cor$rho), ic(rho_b), num(median(rho_b, na.rm = TRUE)),
                 ent(sum(abs(rho_b) > 0.99, na.rm = TRUE)), ent(sum(okc))),
         sprintf(paste0("- **Cambio**: β chl %s → %s; β prof. %s → %s. Ancho del IC bootstrap con correlación libre / sin ella: ",
                        "chl %s, prof. %s (en las mismas réplicas). AIC %s frente a %s (un parámetro más)."),
                 num(f$lineal$beta["chl"]), num(f$lineal_cor$beta["chl"]), num(f$lineal$beta["lprof"]), num(f$lineal_cor$beta["lprof"]),
                 num(rat["chl"]), num(rat["lprof"]), num(f$lineal_cor$aic, 1), num(f$lineal$aic, 1)),
         ctx$texto_cor, "")
  # curva con correlación
  L <- c(L, "## 4. Curva con correlación libre", "",
         if (isTRUE(f$curva_cor$ok)) c(
           sprintf(paste0("Converge. ρ = %s; AIC %s (curva independiente %s). Réplicas que convergen %s de %s. Diferencia ",
                          "máxima entre las dos curvas de la población en el rango: %s en log RSS:"), num(f$curva_cor$rho),
                   num(f$curva_cor$aic, 1), num(f$curva$aic, 1), ent(sum(okb(bc, "curva_cor"))), ent(nrow(bc)),
                   num(max(abs(cv$curva_cor$est - cv$curva$est)))), "",
           tabla(c("Clorofila (mg m⁻³)", "log RSS curva (indep.)", "log RSS curva (corr.)", "IC 95 % bootstrap (corr.)"),
                 lapply(sel, function(i) c(num(g$chl_mg[i], 3), num(cv$curva$est[i]), num(cv$curva_cor$est[i]),
                                           sprintf("[%s; %s]", num(cv$curva_cor$inf[i]), num(cv$curva_cor$sup[i])))))) else
           "**No converge** con todos los datos (Hessiana no definida positiva o error del optimizador): con 11 animales, estimar a la vez dos DE, su correlación y la curvatura es demasiado para la información que hay. Se queda la curva con pendientes independientes.", "")
  # conjunto
  cj <- ctx$conj
  L <- c(L, "## 5. Curva en el modelo conjunto (13 y 17 animales)", "",
         paste0("Curva **solo para los juveniles**: `chl + chl² + lprof + chl × adulto`, pendientes aleatorias en chl y lprof. ",
                "Una curva propia de los adultos (chl² × adulto) no es viable: la informarían 2 (o 6) animales y estadio, ",
                "estación y animal van juntos (`docs/informes/modelo-conjunto.md`). Sin bootstrap (solo AIC y forma)."), "",
         tabla(c("Conjunto", "Animales", "AIC lineal (M1)", "AIC curva", "ΔAIC", "Converge", "log RSS juveniles en P1 / P50 / P99"),
               lapply(names(cj), function(k) with(cj[[k]], c(k, n, num(aic_l, 1), num(aic_c, 1), num(aic_c - aic_l, 1),
                 if (ok) "sí" else "**no**", paste(num(perfil), collapse = " / "))))), "")
  # comprobaciones
  grandes <- unlist(lapply(f, function(x) if (isTRUE(x$ok)) x$beta[abs(x$beta) > 2]))
  L <- c(L, "## 6. Comprobaciones", "",
         sprintf("- Signos y tamaños: %s", if (length(grandes)) paste("**β fuera de [−2; 2]**:", paste(names(grandes), num(grandes), collapse = ", "))
                 else "todos los β están entre −2 y 2 por DE."),
         sprintf("- Correlación chl–profundidad (log10, Pearson): presencias %s; fondo %s (como en el principal).",
                 num(ctx$cor$pres), num(ctx$cor$fondo)),
         sprintf("- Correlación chl–chl²: presencias %s; fondo %s.", num(ctx$cor$c2p), num(ctx$cor$c2f)),
         sprintf(paste0("- Correlación entre las pendientes aleatorias de chl y profundidad: estimada %s (lineal con correlación ",
                        "libre); entre las predicciones por animal del modelo independiente %s."),
                 num(f$lineal_cor$rho), num(ctx$cor_blup)), "",
         "## 7. Reproducibilidad", "",
         sprintf("- R %s.%s, glmmTMB %s. Salidas en `DATOS_DIR/processed/modelos/curva_*.csv` y la figura en `figures/curva/`.",
                 R.version$major, R.version$minor, packageDescription("glmmTMB")$Version), "")
  writeLines(enc2utf8(L), INFORME_CURVA, useBytes = TRUE)
  message("informe: ", INFORME_CURVA)
}

texto_cor <- function(f, bt, orig) {
  dch <- abs(f$lineal_cor$beta["chl"] - f$lineal$beta["chl"])
  paste0("- **Lectura**: ", if (dch < 0.1)
    sprintf(paste0("dejar libre la correlación mueve poco el β de la clorofila (%s, frente a un IC de ancho ~1): el supuesto ",
                   "de pendientes independientes no cambia la lectura, y el modelo con correlación es inestable en el ",
                   "bootstrap. "), num(dch))
    else sprintf("la correlación libre mueve β de la clorofila en %s: el supuesto de independencia sí importa. ", num(dch)),
    "Una correlación negativa quiere decir que los animales que más buscan la clorofila son también los que más buscan lo ",
    "somero (pendiente de profundidad negativa): las dos preferencias van juntas, lo que encaja con la confusión ",
    "clorofila–costa. Con 11 animales esa correlación es muy imprecisa (ver el IC de ρ).")
}

# ------------------------------------------------------------------- main
main_curva <- function() {
  dir.create(FIG, showWarnings = FALSE, recursive = TRUE)
  todo <- leer_datos()
  est <- cargar(todo); esc <- est$esc
  d <- con_chl2(est$d)
  fits <- lapply(MOD, function(s) ajustar_g(d, s))
  for (nm in names(fits)) message(nm, ": ok ", fits[[nm]]$ok, "; ", paste(names(fits[[nm]]$beta), num(fits[[nm]]$beta, 3), collapse = ", "),
                                  "; rho ", num(fits[[nm]]$rho))
  set.seed(SEMILLA)
  ids <- unique(d$animal)
  sorteos <- lapply(seq_len(B), function(b) sample(ids, length(ids), replace = TRUE))  # = modelo.R
  orig <- fread(file.path(SALIDA, "bootstrap.csv"))[seq_len(B)]
  bt <- boot_g(d, sorteos, "lineal_cor")
  nc <- c("lineal", "curva", if (isTRUE(fits$curva_cor$ok)) "curva_cor")
  bc <- boot_g(d, sorteos[seq_len(min(B_CURVA, B))], nc)
  fwrite(bt, file.path(SALIDA, "curva_bootstrap_cor.csv")); fwrite(bc, file.path(SALIDA, "curva_bootstrap.csv"))
  # rejilla y curvas
  allz <- d$chl
  qz <- quantile(allz, c(0.01, 0.99))
  grid <- data.table(z = seq(qz[1], qz[2], length.out = 120))
  grid[, chl_mg := 10^(z * esc$chl[2] + esc$chl[1])]
  curvas <- lapply(setNames(nc, nc), function(nm) {
    ok <- bc[[paste0(nm, ".ok")]] == 1
    B2 <- if (paste0(nm, ".beta.chl2") %in% names(bc)) bc[[paste0(nm, ".beta.chl2")]][ok] else 0
    reps <- sapply(seq_len(sum(ok)), function(i) bc[[paste0(nm, ".beta.chl")]][ok][i] * grid$z + (if (length(B2) > 1) B2[i] else 0) * grid$z^2)
    list(est = unname(lrss(fits[[nm]]$beta, grid$z)), inf = apply(reps, 1, quantile, 0.025), sup = apply(reps, 1, quantile, 0.975), reps = reps)
  })
  fwrite(cbind(grid, as.data.table(lapply(curvas, `[[`, "est"))), file.path(SALIDA, "curva_rejilla.csv"))
  ruta_fig <- file.path(FIG, "curva_clorofila_juveniles.png")
  figura(grid, curvas, d[uso == 1, chl], esc, ruta_fig)
  # conjunto
  conj <- list()
  for (k in c("13 (sin nidificantes)", "17 (con nidificantes)")) {
    dc <- datos_conj(todo, esc, con_nid = startsWith(k, "17"))
    l <- ajustar_g(dc, list(f = c("chl", "lprof", "chl_ad"), a = c("chl", "lprof"), cor = FALSE))
    cc <- ajustar_g(dc, list(f = c("chl", "chl2", "lprof", "chl_ad"), a = c("chl", "lprof"), cor = FALSE))
    conj[[k]] <- list(n = uniqueN(dc$animal), aic_l = l$aic, aic_c = cc$aic, ok = isTRUE(cc$ok),
                      perfil = unname(lrss(cc$beta, quantile(dc[adulto == 0]$chl, c(0.01, 0.5, 0.99)))))
  }
  re <- ranef(fits$lineal$modelo)$cond$animal
  ctx <- list(fits = fits, bt = bt, bc = bc, esc = esc, grid = grid, curvas = curvas, orig = orig, fig = ruta_fig, conj = conj,
              r_chl2 = cor(d$chl, d$chl2),
              cor = list(pres = d[uso == 1, cor(chl, lprof)], fondo = d[uso == 0, cor(chl, lprof)],
                         c2p = d[uso == 1, cor(chl, chl2)], c2f = d[uso == 0, cor(chl, chl2)]),
              cor_blup = cor(re$chl, re$lprof), texto_cor = texto_cor(fits, bt, orig))
  escribir_curva(ctx)
}

main_curva()
