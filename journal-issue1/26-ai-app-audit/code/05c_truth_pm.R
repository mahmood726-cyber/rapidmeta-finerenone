suppressMessages({library(metafor); library(jsonlite)})
here <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)[1])), ".."))
T <- fromJSON(file.path(here, "results", "engine_truth.json"), simplifyVector = FALSE); out <- list()
for (x in T) { yi <- unlist(x$yi); vi <- unlist(x$vi); k <- length(yi); if (k < 2) next
  r <- list(case = x$case, measure = x$measure, k = k)
  for (m in c("PM", "DL")) { fit <- tryCatch(rma(yi, vi, method = m, control = list(tau2.max = 100, threshold = 1e-12, maxiter = 1000)), error = function(e) NULL); if (is.null(fit)) next
    w <- 1 / (vi + fit$tau2); qs <- sum(w * (yi - fit$beta[1])^2) / (k - 1); tc <- qt(.975, k - 1); se <- sqrt(max(1, qs) / sum(w))
    r[[m]] <- list(b = fit$beta[1], tau2 = fit$tau2, qstar = qs, lo = fit$beta[1] - tc * se, hi = fit$beta[1] + tc * se, pi_lo = fit$beta[1] - tc * sqrt(fit$tau2 + fit$se^2), pi_hi = fit$beta[1] + tc * sqrt(fit$tau2 + fit$se^2)) }
  out[[length(out) + 1]] <- r }
write(toJSON(out, auto_unbox = TRUE, digits = 12, na = "null"), file.path(here, "results", "engine_truth_pm.json")); cat("ok", length(out), "\n")
