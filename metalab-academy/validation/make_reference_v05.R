#!/usr/bin/env Rscript
# v0.5 reference: SPECIALIST packages (netmeta, meta) and a newer metafor, from an isolated conda-forge R 4.4.3 environment (see validation/env/).
# Output: validation/reference/reference_v05.json. Packages that could not be installed even there (mada, bayesmeta, dosresmeta, metasens) are NOT benchmarked.
suppressMessages({library(netmeta); library(meta); library(metafor); library(metadat); library(jsonlite)})
CTRL <- list(threshold = 1e-10, tol = 1e-12)
ref <- list(meta = list(R = R.version.string, netmeta = as.character(packageVersion("netmeta")), meta = as.character(packageVersion("meta")), metafor = as.character(packageVersion("metafor")), metadat = as.character(packageVersion("metadat")), generated = format(Sys.time(), "%Y-%m-%d %H:%M:%S %Z")))
bcg <- dat.bcg; nw <- dat.nielweise2007

## ---- netmeta: Hasselblad (1998) smoking cessation, 0.5 added to ALL cells (addincr), reference = no_contact
h <- dat.hasselblad1998
pw <- pairwise(treat = trt, event = xi, n = ni, studlab = study, data = h, sm = "OR", incr = 0.5, method.incr = "all")
res <- list()
for (mt in c("DL", "REML")) {
  nm <- tryCatch(netmeta(pw, reference.group = "no_contact", common = TRUE, random = TRUE, method.tau = mt), error = function(e) conditionMessage(e))
  if (is.character(nm)) { res[[mt]] <- list(error = nm); next }
  tr <- nm$trts; rk <- netrank(nm, small.values = "undesirable")
  res[[mt]] <- list(trts = tr, TE_common = as.numeric(nm$TE.common[tr, "no_contact"]), se_common = as.numeric(nm$seTE.common[tr, "no_contact"]),
                    TE_random = as.numeric(nm$TE.random[tr, "no_contact"]), se_random = as.numeric(nm$seTE.random[tr, "no_contact"]), tau2 = nm$tau^2, Q = nm$Q, df_Q = nm$df.Q,
                    pscore_random = as.numeric(rk$ranking.random[tr]), pscore_common = as.numeric(rk$ranking.common[tr]),
                    league_random = lapply(seq_along(tr), function(i) as.numeric(nm$TE.random[tr[i], tr])))
}
ds <- decomp.design(nm <- netmeta(pw, reference.group = "no_contact", common = TRUE, random = TRUE, method.tau = "REML"))
res$decomp_design_Q <- list(total = ds$Q.decomp$Q[1], between_designs = ds$Q.decomp$Q[3], within = ds$Q.decomp$Q[2])
ref$netmeta <- res

## ---- meta::metabin: Mantel-Haenszel, Peto, inverse variance (REML + HK), BCG and Niel-Weise
cells <- list(bcg = list(ai = bcg$tpos, bi = bcg$tneg, ci = bcg$cpos, di = bcg$cneg), nielweise = list(ai = nw$ai, bi = nw$n1i - nw$ai, ci = nw$ci, di = nw$n2i - nw$ci))
ref$metabin <- list()
for (nmx in names(cells)) {
  A <- cells[[nmx]]; e <- list(data = as.data.frame(A))
  for (smx in c("OR", "RR")) {
    m <- metabin(A$ai, A$ai + A$bi, A$ci, A$ci + A$di, sm = smx, method = "MH", method.tau = "DL", incr = 0.5, method.incr = "only0", MH.exact = FALSE, random = FALSE, common = TRUE)
    e[[paste0("MH_", smx)]] <- list(TE = m$TE.common, se = m$seTE.common, Q = m$Q, k = m$k)
    mx <- metabin(A$ai, A$ai + A$bi, A$ci, A$ci + A$di, sm = smx, method = "MH", incr = 0.5, method.incr = "only0", MH.exact = TRUE, random = FALSE, common = TRUE)   # uncorrected tables, as metafor::rma.mh
    e[[paste0("MHexact_", smx)]] <- list(TE = mx$TE.common, se = mx$seTE.common, Q = mx$Q, k = mx$k)
  }
  m <- metabin(A$ai, A$ai + A$bi, A$ci, A$ci + A$di, sm = "OR", method = "Peto", common = TRUE, random = FALSE); e$Peto_OR <- list(TE = m$TE.common, se = m$seTE.common)
  ref$metabin[[nmx]] <- e
}
A <- cells$bcg
m <- metabin(A$ai, A$ai + A$bi, A$ci, A$ci + A$di, sm = "RR", method = "Inverse", method.tau = "REML", method.random.ci = "HK", common = FALSE, random = TRUE, incr = 0.5, method.incr = "only0")
ref$metabin$bcg$IV_RR_REML_HK <- list(TE = m$TE.random, se = m$seTE.random, lo = m$lower.random, hi = m$upper.random, tau2 = m$tau2, I2 = m$I2 * 100, Q = m$Q)

## ---- meta::metaprop (logit and FT; GLMM shown for documentation of the difference)
prev <- data.frame(xi = c(3, 12, 0, 25, 8, 40, 15, 2), ni = c(40, 80, 25, 150, 60, 300, 90, 35))
ref$prev <- list(data = prev)
for (smx in c("PLO", "PFT")) {
  m <- metaprop(prev$xi, prev$ni, sm = smx, method.tau = "REML", method.ci = "NAsm", incr = 0.5, method = "Inverse", common = FALSE, random = TRUE, method.random.ci = "classic")
  ref$prev[[smx]] <- list(TE = m$TE.random, se = m$seTE.random, tau2 = m$tau2, yi = m$TE, vi = m$seTE^2)
}
g <- tryCatch(metaprop(prev$xi, prev$ni, sm = "PLO", method = "GLMM", common = FALSE, random = TRUE), error = function(e) NULL)
if (!is.null(g)) ref$prev$GLMM <- list(TE = g$TE.random, se = g$seTE.random, tau2 = g$tau2)

## ---- meta::metacor (Fisher z) and metabias (Egger) and trimfill (L0) on BCG
cr <- data.frame(r = c(0.2, 0.35, 0.5, 0.1, 0.45, 0.3), n = c(30, 45, 28, 60, 38, 52))
m <- metacor(cr$r, cr$n, sm = "ZCOR", method.tau = "REML", common = FALSE, random = TRUE); ref$metacor <- list(data = cr, TE = m$TE.random, se = m$seTE.random, tau2 = m$tau2, lo = m$lower.random, hi = m$upper.random)
d <- escalc("RR", ai = A$ai, bi = A$bi, ci = A$ci, di = A$di)
mg <- metagen(TE = d$yi, seTE = sqrt(d$vi), sm = "RR", method.tau = "REML", common = FALSE, random = TRUE)
eb <- metabias(mg, method.bias = "linreg", k.min = 10); ref$egger <- list(bias = eb$estimate["bias"], se_bias = eb$estimate["se.bias"], p = eb$p.value, statistic = eb$statistic)
tf <- trimfill(mg, type = "L"); ref$trimfill_meta <- list(k0 = tf$k0, TE = tf$TE.random, side = if (!is.null(tf$left)) as.character(tf$left) else NA)

## ---- metafor 5.0.1 re-check of the 4.4.0 reference (cross-version agreement)
b <- escalc("RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg); mf <- list()
for (mt in c("REML", "DL", "PM")) { r <- rma(yi, vi, data = b, method = mt, control = CTRL); mf[[mt]] <- c(est = as.numeric(r$beta), se = r$se, tau2 = r$tau2) }
r <- rma(yi, vi, data = b, method = "REML", test = "knha", control = CTRL); mf$knha <- c(est = as.numeric(r$beta), se = r$se, lo = r$ci.lb, hi = r$ci.ub)
r <- rma(yi, vi, mods = ~ ablat, data = b, method = "REML", control = CTRL); mf$metareg <- c(r$beta, tau2 = r$tau2)
kon <- dat.konstantopoulos2011; r <- rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, method = "REML"); mf$kon <- c(beta = as.numeric(r$beta), s2d = r$sigma2[1], s2s = r$sigma2[2])
r <- rma(yi, vi, data = b, method = "REML", control = CTRL); tfm <- trimfill(r, estimator = "L0"); mf$trimfill <- c(k0 = tfm$k0, est = as.numeric(tfm$beta))
ref$metafor5 <- mf

## ---- weightr / metafor selmodel on BCG (documentation only: selection models are NOT implemented in MetaLab)
suppressMessages(library(weightr))
sm <- tryCatch({ s <- selmodel(rma(yi, vi, data = b, method = "ML"), type = "stepfun", steps = 0.025); c(est = as.numeric(s$beta), tau2 = s$tau2) }, error = function(e) NULL)
ref$selmodel_doc <- list(metafor_stepfun_0025 = sm)

write(toJSON(ref, auto_unbox = TRUE, digits = NA, na = "null", null = "null"), "validation/reference/reference_v05.json")
cat("wrote reference_v05.json\n")
