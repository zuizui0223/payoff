#!/usr/bin/env Rscript
options(stringsAsFactors=FALSE)
LEADS <- c(0,3,7,10,14,21,28)
DELAYS <- c(0,1,3,7,10,14,21)
GRID <- expand.grid(lead=LEADS,delay=DELAYS)
gate <- function(x,L,D) {
  decision <- x$model0_pred_day-L
  available <- x$source_day+D<=decision
  prediction <- ifelse(available,x$oracle_pred_day,x$model0_pred_day)
  # No realized target enters policy above.
  pre <- decision<x$target_day
  baseline <- (x$target_day-x$model0_pred_day)^2
  error <- (x$target_day-prediction)^2
  gain <- baseline-error
  stopifnot(all(is.finite(gain)),all(gain[!available]==0),
            all(prediction[!available]==x$model0_pred_day[!available]))
  list(decision=decision,available=available,prediction=prediction,pre=pre,
       baseline=baseline,error=error,gain=gain,
       pre_gain=ifelse(pre,gain,0),post_gain=ifelse(pre,0,gain))
}
if ("--synthetic-only" %in% commandArgs(trailingOnly=TRUE)) {
  x <- data.frame(model0_pred_day=c(100,100,100),oracle_pred_day=c(95,105,98),
                  source_day=c(84,86,96),target_day=c(96,90,110))
  a <- gate(x,7,7); z <- x; z$target_day <- z$target_day+30
  y <- gate(z,7,7); q <- gate(x,3,11); p <- gate(x,10,7)
  stopifnot(identical(a$available,c(TRUE,TRUE,FALSE)),
            identical(a$prediction,y$prediction),
            identical(a$decision,y$decision),
            identical(a$available,y$available),
            identical(a$available,q$available),
            identical(a$gain,q$gain),
            all(p$available<=a$available),
            all(a$pre_gain+a$post_gain==a$gain),
            nrow(GRID)==49L)
  cat("Synthetic grid gate, target nonleakage, decomposition: PASS\n")
  quit(status=0)
}
# Reexecute original source verification and unmodified #398 oracle/availability runner.
ctx <- new.env(parent=globalenv())
sys.source("analysis/movement_phenology/payoff_b_modis_observable_cue_gate_20261117.R",envir=ctx)
d <- ctx$d
stopifnot(nrow(d)==624L,length(unique(d$pair_idx))==104L,
          length(unique(d$source_cell))==88L,
          all(table(d$period)==312L),!anyDuplicated(d[,c("pair_idx","period","year")]))
blocks <- sort(unique(as.character(d$source_cell)))
# Paired bootstrap, same draws for both periods and all grid settings.
set.seed(20261117L)
W <- t(replicate(10000L,tabulate(match(sample(blocks,length(blocks),replace=TRUE),blocks),
                                nbins=length(blocks))))
blocksum <- function(x,block) vapply(blocks,function(b) sum(x[block==b]),numeric(1))
ci <- function(x) unname(quantile(x,c(.025,.975)))
metric <- c("total","pretarget","posttarget")
rows <- list(); boots <- list(); delta_rows <- list()
for(per in c("early","late")) {
  x <- d[d$period==per,]
  block <- as.character(x$source_cell)
  base <- (x$target_day-x$model0_pred_day)^2
  den <- sum(base)
  bd <- drop(W %*% blocksum(base,block))
  stopifnot(den>0,all(bd>0))
  bp <- list()
  prev <- list()
  for(i in seq_len(nrow(GRID))) {
    L <- GRID$lead[i]; D <- GRID$delay[i]
    a <- gate(x,L,D)
    # Gating depends only on total L+D; chronology partition need not.
    s <- as.character(L+D)
    if(!is.null(prev[[s]])) {
      stopifnot(identical(prev[[s]]$available,a$available),
                identical(prev[[s]]$gain,a$gain))
    } else prev[[s]] <- list(available=a$available,gain=a$gain)
    if(i>1L) for(j in seq_len(i-1L)) {
      if(GRID$lead[j]+GRID$delay[j]<=L+D)
        stopifnot(all(a$available<=prev[[as.character(GRID$lead[j]+GRID$delay[j])]]$available))
    }
    g <- cbind(total=a$gain,pretarget=a$pre_gain,posttarget=a$post_gain)
    est <- colSums(g)/den
    stopifnot(abs(est[1]-est[2]-est[3])<1e-10)
    if(L==7 && D==7) {
      expected <- if(per=="early") c(.001605643,.000502,5,306,4) else
                                    c(.220805535,.000896,43,219,12)
      stopifnot(abs(est[1]-expected[1])<2e-8,
                abs(est[2]-expected[2])<6e-7,
                sum(a$available)==expected[3],sum(a$pre)==expected[4],
                sum(a$available&a$pre)==expected[5])
    }
    mat <- vapply(seq_len(ncol(g)),function(k) blocksum(g[,k],block),numeric(length(blocks)))
    B <- sweep(W%*%mat,1,bd,"/")
    bp[[i]] <- B
    pd <- sum(base[a$pre])
    row <- data.frame(period=per,lead_days=L,report_delay_days=D,n=nrow(x),
        n_available=sum(a$available),n_decision_pretarget=sum(a$pre),
        n_available_pretarget=sum(a$available&a$pre),
        n_available_post_or_on_target=sum(a$available&!a$pre),
        baseline_sse=den,pretarget_baseline_sse=pd,
        baseline_rmse=sqrt(mean(base)),gated_rmse=sqrt(mean(a$error)),
        conditional_pretarget_skill=if(pd>0)sum(a$pre_gain)/pd else NA_real_)
    for(k in seq_along(metric)) {
      nm <- metric[k]; interval <- ci(B[,k])
      row[[paste0(nm,"_gain")]] <- unname(est[k])
      row[[paste0(nm,"_ci_low")]] <- interval[1]
      row[[paste0(nm,"_ci_high")]] <- interval[2]
    }
    rows[[length(rows)+1L]] <- row
  }
  boots[[per]] <- bp
}
out <- do.call(rbind,rows)
# Explicitly pair period estimates by grid position, same source-cell draw.
e <- out[out$period=="early",]; l <- out[out$period=="late",]
stopifnot(nrow(out)==98L,identical(e$lead_days,l$lead_days),
          identical(e$report_delay_days,l$report_delay_days))
for(i in seq_len(nrow(GRID))) {
  row <- data.frame(lead_days=GRID$lead[i],report_delay_days=GRID$delay[i])
  diffB <- boots$late[[i]]-boots$early[[i]]
  for(k in seq_along(metric)) {
    nm <- metric[k]; v <- paste0(nm,"_gain")
    interval <- ci(diffB[,k])
    row[[paste0(nm,"_gain_change")]] <- l[[v]][i]-e[[v]][i]
    row[[paste0(nm,"_change_ci_low")]] <- interval[1]
    row[[paste0(nm,"_change_ci_high")]] <- interval[2]
  }
  delta_rows[[i]] <- row
}
delta <- do.call(rbind,delta_rows)
stopifnot(nrow(delta)==49L)
dir.create("outputs",showWarnings=FALSE,recursive=TRUE)
write.csv(out,"outputs/payoff_b_modis_deadline_delay_grid_period.csv",row.names=FALSE)
write.csv(delta,"outputs/payoff_b_modis_deadline_delay_grid_change.csv",row.names=FALSE)
cat("49 cells x 2 periods, 49 paired changes; source and 7+7 reproduction PASS\n")
print(out[,c("period","lead_days","report_delay_days","n_available",
             "n_available_pretarget","total_gain","pretarget_gain","posttarget_gain")],
      row.names=FALSE,digits=6)
print(delta,row.names=FALSE,digits=6)
cat("Exploratory hypothetical chronology only; no animal information or fitness measured.\n")
