# p-valores orientativos del modelo principal de juveniles (y de la curva y la correlación libre), junto a los IC.
#
# Por petición expresa; el resto de informes no lleva p-valores. Con 11 animales son orientativos: se interpretan el
# IC y la magnitud, no un umbral, y no sirven para elegir entre modelos (eso, AIC y forma de la curva).
#
# - Wald: del modelo mixto (glmmTMB), 2 · Φ(−|β / EE|).
# - Permutación dentro del animal-día: en cada réplica se elige al azar cuál de los puntos de cada estrato es la
#   presencia y se reajusta. Contrasta la hipótesis nula conjunta «ningún animal selecciona ninguna covariable»; con
#   pendientes heterogéneas entre animales, da p más pequeños que un contraste de la media. B_PERM = 999 (resolución
#   0,001), semilla 20261008. p = (1 + #{|β*| ≥ |β|}) / (1 + réplicas que convergen).
# - Cambio de signo por animal (contraste de la media entre animales): β de un clogit por animal (como el paso 1 de
#   modelo.R), combinados por DerSimonian-Laird; se enumeran las 2^11 = 2.048 combinaciones de signos. Contrasta
#   «la media de las pendientes es 0» para cada covariable dada la otra, si las pendientes son simétricas alrededor de
#   su media [supuesto]. Exacto, sin semilla.
# - IC: los bootstrap de animales ya calculados (bootstrap.csv; curva_bootstrap.csv; curva_bootstrap_cor.csv).
#
# Uso (desde la raíz del repositorio):
#   Rscript src/modelo/pvalores.R              # B_PERM = 999
#   Rscript src/modelo/pvalores.R --Bp 49      # prueba
# Salidas: docs/informes/modelo-pvalores.md y DATOS_DIR/processed/modelos/pvalores_{permutacion,signos}.csv

local({
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  source(file.path(dirname(normalizePath(f)), "modelo.R"))
})

B_PERM <- if ("--Bp" %in% args) as.integer(args[which(args == "--Bp") + 1]) else 999L
INFORME_P <- file.path(dir_salida("informes"), "modelo-pvalores.md")
SALIDA <- file.path(dir_datos(), "processed", "modelos")
MOD <- list(
  lineal     = list(f = c("chl", "lprof"), a = c("chl", "lprof"), cor = FALSE),
  curva      = list(f = c("chl", "chl2", "lprof"), a = c("chl", "lprof"), cor = FALSE),
  lineal_cor = list(f = c("chl", "lprof"), a = c("chl", "lprof"), cor = TRUE))
ETQ <- c(lineal = "Principal (lineal, pendientes independientes)", curva = "Curva (chl + chl²)",
         lineal_cor = "Lineal, correlación libre entre pendientes")
NOMB <- c(chl = "log10 chl (a)", chl2 = "(log10 chl (a))² — curvatura", lprof = "log10 profundidad")

ajustar_p <- function(d, s) {
  re <- if (s$cor) sprintf("(0 + %s | animal)", paste(s$a, collapse = " + ")) else paste0("(0 + ", s$a, " | animal)", collapse = " + ")
  f <- as.formula(paste("uso ~ -1 +", paste(s$f, collapse = " + "), "+ (1 | estrato) +", re))
  nth <- if (s$cor) length(s$a) * (length(s$a) + 1) / 2 else length(s$a)
  m <- tryCatch(suppressWarnings(glmmTMB(f, family = poisson, data = d, map = list(theta = factor(c(NA, seq_len(nth)))),
                                         start = list(theta = c(LOG_SD_ESTRATO, rep(0, nth))))), error = function(e) NULL)
  if (is.null(m)) return(list(ok = FALSE, beta = setNames(rep(NA_real_, length(s$f)), s$f)))
  b <- fixef(m)$cond[s$f]
  list(ok = m$fit$convergence == 0 && isTRUE(m$sdr$pdHess), beta = b, se = sqrt(diag(vcov(m)$cond))[s$f])
}

p_perm <- function(obs, perm) (1 + sum(abs(perm) >= abs(obs))) / (1 + length(perm))
fp <- function(p) ifelse(is.na(p), "—", ifelse(p < 0.001, "< 0,001", num(p, 3)))

# ---------------------------------------------------------- permutación
permutar <- function(d, B) {
  # d ordenado por estrato; en cada réplica, una fila al azar de cada estrato pasa a ser la presencia
  filas <- split(seq_len(nrow(d)), d$estrato)
  set.seed(SEMILLA)
  sorteos <- lapply(seq_len(B), function(b) vapply(filas, function(i) i[sample.int(length(i), 1)], integer(1)))
  una <- function(pres) {
    x <- copy(d); x$uso <- 0L; x$uso[pres] <- 1L
    unlist(lapply(names(MOD), function(nm) {
      r <- ajustar_p(x, MOD[[nm]])
      setNames(c(as.numeric(isTRUE(r$ok)), r$beta), paste0(nm, ".", c("ok", paste0("beta.", MOD[[nm]]$f))))
    }))
  }
  cl <- makeCluster(max(1L, min(detectCores() - 2L, 10L)))
  on.exit(stopCluster(cl))
  clusterEvalQ(cl, suppressPackageStartupMessages({library(data.table); library(glmmTMB)}))
  clusterExport(cl, c("d", "ajustar_p", "MOD", "LOG_SD_ESTRATO"), envir = environment())
  t0 <- Sys.time()
  r <- parLapplyLB(cl, sorteos, una)
  message(sprintf("permutación: %d réplicas en %.1f min", B, as.numeric(difftime(Sys.time(), t0, units = "mins"))))
  as.data.table(do.call(rbind, r))
}

# ------------------------------------------------- cambio de signo por animal
signos <- function(d, vars) {
  pa <- clogit_animal(d, vars)
  ani <- unique(pa$animal)
  k <- length(ani)
  combos <- as.matrix(expand.grid(rep(list(c(1, -1)), k)))
  obs <- dos_pasos(pa)
  res <- lapply(vars, function(v) {
    x <- pa[var == v][match(ani, animal)]
    stat <- apply(combos, 1, function(s) dos_pasos(data.table(var = v, beta = s * x$beta, se = x$se))$beta)
    data.table(var = v, beta_dl = obs[var == v, beta], p = mean(abs(stat) >= abs(obs[var == v, beta]) - 1e-12),
               combinaciones = nrow(combos), animales = k)
  })
  rbindlist(res)
}

# ---------------------------------------------------------------- informe
escribir_p <- function(ctx) {
  ob <- ctx$obs; pm <- ctx$perm; sg <- ctx$sg; bts <- ctx$bts
  filas <- list()
  for (nm in names(MOD)) for (v in MOD[[nm]]$f) {
    okp <- pm[[paste0(nm, ".ok")]] == 1
    bx <- bts[[nm]]
    ok_b <- bx$ok
    filas[[length(filas) + 1]] <- c(ETQ[nm], NOMB[v], num(ob[[nm]]$beta[v]),
      sprintf("%s (B = %s; convergen %s)", ic(bx$b[[v]][ok_b]), ent(length(ok_b)), ent(sum(ok_b))),
      fp(2 * pnorm(-abs(ob[[nm]]$beta[v] / ob[[nm]]$se[v]))),
      fp(p_perm(ob[[nm]]$beta[v], pm[[paste0(nm, ".beta.", v)]][okp])),
      { s <- sg[[nm]]; if (!is.null(s) && v %in% s$var) fp(s[var == v, p]) else "—" })
  }
  conv <- lapply(names(MOD), function(nm) c(ETQ[nm], if (isTRUE(ob[[nm]]$ok)) "sí" else "**no**",
                                             sprintf("%s de %s", ent(sum(bts[[nm]]$ok)), ent(length(bts[[nm]]$ok))),
                                             sprintf("%s de %s", ent(sum(pm[[paste0(nm, ".ok")]] == 1)), ent(nrow(pm))),
                                             if (nm == "lineal_cor") "los mismos que el principal (no estima la correlación)" else
                                               sprintf("%s animales, %s combinaciones", sg[[nm]]$animales[1], ent(sg[[nm]]$combinaciones[1]))))
  L <- c("# p-valores orientativos del modelo de juveniles", "",
         "Generado por `src/modelo/pvalores.R`. **No se edita a mano.**", "",
         paste0("> **Advertencia.** Con 11 juveniles estos p-valores son **orientativos**. Lo que se interpreta es el ",
                "**intervalo de confianza y la magnitud** de β (por 1 DE), no si p queda por encima o por debajo de 0,05. ",
                "No sirven para elegir entre modelos: para eso, el AIC y la forma de la curva (`docs/informes/modelo-curva.md`). ",
                "El resto de informes del proyecto no lleva p-valores a propósito."), "",
         "## 1. Tabla", "",
         sprintf("Escenario **%s**, fondo **`%s`**, clorofila (a), %d juveniles, %s animal-días. β por 1 DE (estandarización del principal).",
                 ESCENARIO, CONJUNTO, uniqueN(ctx$d$animal), ent(uniqueN(ctx$d$estrato))), "",
         tabla(c("Modelo", "Término", "β", "IC 95 % bootstrap de animales", "p Wald", "p permutación en el animal-día",
                 "p cambio de signo por animal"), filas, c("---", "---", "---:", "---:", "---:", "---:", "---:")), "",
         "## 2. Qué contrasta cada p", "",
         "- **Wald**: β / EE del modelo mixto frente a una normal. Depende de que el modelo esté bien especificado y de la aproximación normal con 11 animales; es el más optimista de los tres.",
         sprintf(paste0("- **Permutación en el animal-día** (B = %s, semilla `%d`, p = (1 + nº de |β*| ≥ |β|) / (1 + réplicas que ",
                        "convergen), resolución 0,001): en cada réplica se elige al azar cuál de los puntos de cada animal-día es la ",
                        "presencia y se reajusta el mismo modelo. La hipótesis nula es **conjunta y fuerte**: ningún animal ",
                        "selecciona nada (ni clorofila ni profundidad). No es «la media de la clorofila es 0 dada la profundidad»: ",
                        "si los animales seleccionan distinto (4 de 11 con clorofila negativa), este p sale más pequeño que el de ",
                        "un contraste de la media."), ent(nrow(pm)), SEMILLA),
         paste0("- **Cambio de signo por animal** (exacto, 2^11 = 2.048 combinaciones, sin semilla): β de un clogit por animal ",
                "combinados por DerSimonian-Laird, como el paso 1 de `modelo.R`. Bajo «la media de las pendientes es 0» y ",
                "pendientes simétricas [supuesto], cambiar el signo de cada animal no cambia la distribución. Es el contraste ",
                "**a nivel de animal** de la media de cada efecto, dada la otra covariable: el que corresponde a la pregunta."),
         "- **IC bootstrap**: los ya calculados (`modelo.R` B = 1.000; `curva.R` B = 200 para la curva y B = 1.000 para la correlación libre). En la correlación libre el IC sale de las réplicas que convergen (una selección: ver `docs/informes/modelo-curva.md`).",
         "- En la **curva**, el p del término lineal depende del centrado y no se interpreta solo; el de la curvatura (chl²) es el único que tiene lectura propia, y aun así la forma se juzga con la curva y el AIC.", "",
         "## 3. Convergencia", "",
         tabla(c("Modelo", "Ajuste con todos los datos", "Réplicas bootstrap que convergen", "Permutaciones que convergen", "Cambio de signo"),
               conv, c("---", "---", "---:", "---:", "---")), "",
         sprintf(paste0("Las permutaciones que no convergen se descartan (también es una selección). Distribución de β de la ",
                        "clorofila bajo la permutación (principal): media %s, DE %s; el β observado está a %s DE."),
                 num(mean(pm$lineal.beta.chl[pm$lineal.ok == 1])), num(sd(pm$lineal.beta.chl[pm$lineal.ok == 1])),
                 num(ob$lineal$beta["chl"] / sd(pm$lineal.beta.chl[pm$lineal.ok == 1]), 1)), "",
         "## 4. Lectura", "", ctx$lectura, "",
         "## 5. Reproducibilidad", "",
         sprintf("- R %s.%s, glmmTMB %s. Salidas en `DATOS_DIR/processed/modelos/pvalores_*.csv`.", R.version$major,
                 R.version$minor, packageDescription("glmmTMB")$Version), "")
  writeLines(enc2utf8(L), INFORME_P, useBytes = TRUE)
  message("informe: ", INFORME_P)
}

lectura_p <- function(ob, pm, sg) {
  okp <- pm$lineal.ok == 1
  pw <- function(v) 2 * pnorm(-abs(ob$lineal$beta[v] / ob$lineal$se[v]))
  pp <- function(v) p_perm(ob$lineal$beta[v], pm[[paste0("lineal.beta.", v)]][okp])
  ps <- function(v) sg$lineal[var == v, p]
  c(sprintf(paste0("- **Clorofila (principal)**: β %s; p Wald %s, permutación %s, cambio de signo %s. %s El cambio de ",
                   "signo, que contrasta la media entre animales, es el que va con el IC bootstrap. La lectura no cambia: ",
                   "efecto positivo de tamaño moderado (exp(β) ≈ %s por DE) e impreciso."),
            num(ob$lineal$beta["chl"]), fp(pw("chl")), fp(pp("chl")), fp(ps("chl")),
            if (pp("chl") < min(pw("chl"), ps("chl")))
              "La permutación en el animal-día da el p más pequeño porque contrasta «nadie selecciona nada», no la media." else
              "La permutación en el animal-día no da el p más pequeño: raro para una nula más fuerte; revisar.",
            num(exp(ob$lineal$beta["chl"]))),
    sprintf("- **Profundidad (principal)**: β %s; p Wald %s, permutación %s, cambio de signo %s.",
            num(ob$lineal$beta["lprof"]), fp(pw("lprof")), fp(pp("lprof")), fp(ps("lprof"))),
    "- Si los tres p no coinciden, no es una contradicción: contrastan hipótesis distintas (sección 2). Para el artículo, el IC bootstrap y, si se pide un p, el de cambio de signo por animal.")
}

# ------------------------------------------------------------------- main
main_p <- function() {
  est <- cargar(); d <- est$d
  d[, chl2 := chl^2]
  setorder(d, estrato, -uso)
  ob <- lapply(MOD, function(s) ajustar_p(d, s))
  for (nm in names(ob)) message(nm, ": ok ", ob[[nm]]$ok, "; ", paste(names(ob[[nm]]$beta), num(ob[[nm]]$beta, 3), collapse = ", "))
  pm <- permutar(d, B_PERM)
  fwrite(pm, file.path(SALIDA, "pvalores_permutacion.csv"))
  sg <- list(lineal = signos(d, c("chl", "lprof")), curva = signos(d, c("chl", "chl2", "lprof")))
  fwrite(rbindlist(lapply(names(sg), function(nm) sg[[nm]][, modelo := nm])), file.path(SALIDA, "pvalores_signos.csv"))
  # IC bootstrap ya calculados
  b0 <- fread(file.path(SALIDA, "bootstrap.csv")); bc <- fread(file.path(SALIDA, "curva_bootstrap.csv"))
  bk <- fread(file.path(SALIDA, "curva_bootstrap_cor.csv"))
  bts <- list(lineal = list(ok = b0$principal.ok == 1, b = list(chl = b0$principal.beta.chl, lprof = b0$principal.beta.lprof)),
              curva = list(ok = bc$curva.ok == 1, b = list(chl = bc$curva.beta.chl, chl2 = bc$curva.beta.chl2, lprof = bc$curva.beta.lprof)),
              lineal_cor = list(ok = bk$lineal_cor.ok == 1, b = list(chl = bk$lineal_cor.beta.chl, lprof = bk$lineal_cor.beta.lprof)))
  escribir_p(list(obs = ob, perm = pm, sg = sg, bts = bts, d = d, lectura = lectura_p(ob, pm, sg)))
}

main_p()
