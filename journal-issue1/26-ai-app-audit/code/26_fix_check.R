# Post hoc: metafor trimfill (L0, DL, side chosen by metafor) on the engine test cases, to check the later repair.
suppressMessages({library(metafor); library(jsonlite)})
here <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)[1])), ".."))
cs <- fromJSON(file.path(here, "results", "engine_truth.json"), simplifyVector = FALSE)
out <- list()
for (x in cs) { if (x$k < 3) next
  yi <- unlist(x$yi); vi <- unlist(x$vi)
  tf <- try(trimfill(rma(yi, vi, method = "DL"), estimator = "L0"), silent = TRUE)
  if (inherits(tf, "try-error")) { cat("metafor did not converge:", x$case, x$measure, "\n"); next }
  out[[length(out) + 1]] <- list(case = x$case, measure = x$measure, yi = yi, vi = vi, k0 = tf$k0, b = tf$beta[1], side = tf$side) }
write(toJSON(out, auto_unbox = TRUE, digits = 12), file.path(here, "results", "fix_check_truth.json"))
