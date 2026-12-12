# metafor truth for the engine comparison (PLAN section 5). Writes results/engine_truth.json
suppressMessages({library(metafor); library(jsonlite)})
here <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)[1])), ".."))
cases <- list()
add <- function(name, tE, tN, cE, cN, note = "") cases[[name]] <<- list(name = name, tE = tE, tN = tN, cE = cE, cN = cN, note = note)
data(dat.bcg, package = "metadat");           add("bcg", dat.bcg$tpos, dat.bcg$tpos + dat.bcg$tneg, dat.bcg$cpos, dat.bcg$cpos + dat.bcg$cneg, "metadat::dat.bcg")
data(dat.hine1989, package = "metadat");      add("hine1989", dat.hine1989$ai, dat.hine1989$n1i, dat.hine1989$ci, dat.hine1989$n2i, "metadat::dat.hine1989")
data(dat.nielweise2007, package = "metadat"); add("nielweise2007", dat.nielweise2007$ai, dat.nielweise2007$n1i, dat.nielweise2007$ci, dat.nielweise2007$n2i, "metadat::dat.nielweise2007 (zero cells)")
data(dat.egger2001, package = "metadat");     add("egger2001", dat.egger2001$ai, dat.egger2001$n1i, dat.egger2001$ci, dat.egger2001$n2i, "metadat::dat.egger2001 (magnesium)")
data(dat.li2007, package = "metadat");        add("li2007", dat.li2007$ai, dat.li2007$n1i, dat.li2007$ci, dat.li2007$n2i, "metadat::dat.li2007")
data(dat.damico2009, package = "metadat");    add("damico2009", dat.damico2009$xt, dat.damico2009$nt, dat.damico2009$xc, dat.damico2009$nc, "metadat::dat.damico2009")
data(dat.yusuf1985, package = "metadat"); y <- dat.yusuf1985; tb <- table(y$table); tt <- as.integer(names(tb)[which(tb >= 8)[1]]); ys <- y[y$table == tt, ]
add("yusuf1985_t", ys$ai, ys$n1i, ys$ci, ys$n2i, paste("metadat::dat.yusuf1985 table", tt))
add("k1", 12, 100, 20, 100, "single trial")
add("k2", c(12, 30), c(100, 200), c(20, 41), c(100, 200), "two trials")
add("k3_homog", c(10, 20, 30), c(100, 200, 300), c(20, 40, 60), c(100, 200, 300), "identical ORs (tau2=0)")
add("k3_zero", c(0, 5, 9), c(50, 80, 120), c(3, 9, 14), c(50, 80, 120), "one zero cell")
set.seed(20261209); k <- 35; nn <- sample(60:400, k, TRUE); pc <- runif(k, .05, .3); th <- rnorm(k, log(.8), .25)
cE <- rbinom(k, nn, pc); tE <- rbinom(k, nn, plogis(qlogis(pc) + th)); add("sim_k35", tE, nn, cE, nn, "simulated, k=35, seed 20261209 (df > 30)")
out <- list()
for (cs in cases) for (m in c("OR", "RR")) {
  d <- escalc(measure = m, ai = cs$tE, n1i = cs$tN, ci = cs$cE, n2i = cs$cN, add = 1/2, to = "only0", drop00 = TRUE)
  ok <- !is.na(d$yi) & !is.na(d$vi); yi <- d$yi[ok]; vi <- d$vi[ok]; k <- length(yi)
  r <- list(case = cs$name, measure = m, k = k, note = cs$note, yi = yi, vi = vi, tE = cs$tE, tN = cs$tN, cE = cs$cE, cN = cs$cN)
  if (k >= 2) {
    ctl <- list(threshold = 1e-12, maxiter = 1000); rr <- rma(yi, vi, method = "REML", control = ctl); rd <- rma(yi, vi, method = "DL"); rf <- rma(yi, vi, method = "FE")
    w <- 1 / (vi + rr$tau2); qs <- sum(w * (yi - rr$beta[1])^2) / (k - 1)
    tc <- qt(.975, k - 1); seK <- sqrt(qs / sum(w)); seF <- sqrt(max(1, qs) / sum(w))
    Qf <- rf$QE; I2h <- if (Qf > k - 1) 100 * (Qf - (k - 1)) / Qf else 0
    r$reml <- list(b = rr$beta[1], se = rr$se, tau2 = rr$tau2, lo = rr$ci.lb, hi = rr$ci.ub)
    r$dl <- list(b = rd$beta[1], se = rd$se, tau2 = rd$tau2, lo = rd$ci.lb, hi = rd$ci.ub)
    r$Q <- Qf; r$I2_higgins <- I2h; r$qstar <- qs
    r$knha_raw <- list(lo = rr$beta[1] - tc * seK, hi = rr$beta[1] + tc * seK)
    r$knha_floor <- list(lo = rr$beta[1] - tc * seF, hi = rr$beta[1] + tc * seF)
    r$pi_t_km1 <- list(lo = rr$beta[1] - tc * sqrt(rr$tau2 + rr$se^2), hi = rr$beta[1] + tc * sqrt(rr$tau2 + rr$se^2))
    if (k >= 3) {
      pr <- predict(rr); r$pi_metafor_z <- list(lo = pr$pi.lb, hi = pr$pi.ub)
      rg <- try(regtest(rr, model = "lm"), silent = TRUE); if (!inherits(rg, "try-error")) r$egger <- list(zval = rg$zval, pval = rg$pval, est = rg$est, int = unname(rg$fit$coefficients[2]))
      for (est in c("L0", "R0")) { tf <- try(trimfill(rd, estimator = est, side = "left"), silent = TRUE)
        if (!inherits(tf, "try-error")) r[[paste0("tf_", est)]] <- list(k0 = tf$k0, b = tf$beta[1]) }
    }
  } else r$single <- list(b = yi[1], se = sqrt(vi[1]))
  out[[length(out) + 1]] <- r
}
write(toJSON(out, auto_unbox = TRUE, digits = 12, na = "null"), file.path(here, "results", "engine_truth.json"))
cat("cases:", length(out), "\n"); writeLines(capture.output(sessionInfo())[1:3], file.path(here, "results", "R_session.txt"))
