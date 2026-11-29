#!/usr/bin/env Rscript
options(stringsAsFactors=FALSE)
delays <- c(7,0)
valid_day <- function(x) is.finite(x) & x >= 1 & x <= 366
fit_checked <- function(form,train) {
  m <- lm(form,data=train)
  stopifnot(m$rank==length(coef(m)),all(is.finite(coef(m))))
  m
}
fit_fold <- function(train) {
  train <- train[valid_day(train$mean_greenup),,drop=FALSE]
  stopifnot(nrow(train)>0)
  list(calendar_deadline=fit_checked(spring_q10~site+yr,train),
       calendar_base=fit_checked(spring_q50~site+yr,train),
       calendar_aug=fit_checked(spring_q50~site+yr+mean_greenup,train),
       stage_base=fit_checked(spring_q50~site+yr+spring_q10,train),
       stage_aug=fit_checked(spring_q50~site+yr+spring_q10+mean_greenup,train),
       sites=unique(train$site))
}
policy <- function(models,test,scenario,delay) {
  stopifnot(all(test$site %in% models$sites),delay %in% delays)
  # Build prediction inputs explicitly, without heldout target or q90.
  x <- test[,c("site","yr","mean_greenup"),drop=FALSE]
  if (scenario=="calendar") {
    deadline <- as.numeric(predict(models$calendar_deadline,x))
    base <- as.numeric(predict(models$calendar_base,x))
    aug <- models$calendar_aug
  } else if (scenario=="stage") {
    x$spring_q10 <- test$spring_q10
    deadline <- x$spring_q10
    base <- as.numeric(predict(models$stage_base,x))
    aug <- models$stage_aug
  } else stop("unknown scenario")
  eligible <- valid_day(x$mean_greenup) & x$mean_greenup+delay<=deadline
  pred <- base
  if (any(eligible)) pred[eligible] <- as.numeric(predict(aug,x[eligible,,drop=FALSE]))
  stopifnot(all(is.finite(c(deadline,base,pred))),all(pred[!eligible]==base[!eligible]))
  list(deadline=deadline,base=base,pred=pred,eligible=eligible)
}
if ("--synthetic-only" %in% commandArgs(trailingOnly=TRUE)) {
  set.seed(21)
  tr <- expand.grid(site=c("A","B","C"),yr=1:8)
  tr$spring_q10 <- 90+tr$yr+rnorm(nrow(tr))
  tr$mean_greenup <- 80+tr$yr+rnorm(nrow(tr),0,3)
  tr$spring_q50 <- tr$spring_q10+10+rnorm(nrow(tr))
  tr$spring_q90 <- tr$spring_q50+10
  m <- fit_fold(tr)
  x <- tr[1:3,]; x$yr <- 9; x$mean_greenup <- c(-27,50,150)
  y <- x; y$spring_q50 <- y$spring_q50+100; y$spring_q90 <- y$spring_q90+100
  for (s in c("calendar","stage")) {
    a <- policy(m,x,s,7); b <- policy(m,y,s,7)
    stopifnot(identical(a,b),!a$eligible[1],!a$eligible[3],a$eligible[2])
  }
  y$spring_q10 <- y$spring_q10+40
  stopifnot(identical(policy(m,x,"calendar",7),policy(m,y,"calendar",7)))
  cat("SYNTHETIC POLICY NONLEAKAGE PASS\n"); quit(status=0)
}
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==2L)
z <- read.csv(args[1],stringsAsFactors=FALSE)
cols <- c("site","year","spring_q10","spring_q50","spring_q90","mean_greenup","spring_mean_temp")
stopifnot(all(cols %in% names(z)),nrow(z)==833L,length(unique(z$site))==53L,
          !anyDuplicated(z[,c("site","year")]),identical(sort(unique(z$year)),2003:2018))
d <- z[complete.cases(z[,c("spring_q50","spring_mean_temp","mean_greenup")]),cols]
stopifnot(nrow(d)==828L,all(complete.cases(d)),all(valid_day(d$spring_q10)),
          all(valid_day(d$spring_q50)),all(valid_day(d$spring_q90)),
          all(d$spring_q10<=d$spring_q50),all(d$spring_q50<=d$spring_q90))
v <- valid_day(d$mean_greenup)
stopifnot(sum(!v)==1L,d$mean_greenup[!v]==-27,d$year[!v]==2012,
          sum(d$mean_greenup[v]<d$spring_q10[v])==455L,
          sum(d$mean_greenup[v]<d$spring_q50[v])==739L)
d$yr <- d$year-2003L
years <- 2008:2018
rows <- list()
for (y in years) {
  tr <- d[d$year<y,]; te <- d[d$year==y,]
  stopifnot(nrow(te)>0,max(tr$year)<min(te$year))
  m <- fit_fold(tr)
  for (s in c("calendar","stage")) for (D in delays) {
    a <- policy(m,te,s,D)
    base <- (te$spring_q50-a$base)^2
    err <- (te$spring_q50-a$pred)^2
    gain <- base-err
    pre <- a$deadline<te$spring_q50
    stopifnot(all(gain[!a$eligible]==0),
              abs(mean(gain)-mean(ifelse(pre,gain,0))-mean(ifelse(pre,0,gain)))<1e-9)
    rows[[length(rows)+1L]] <- data.frame(year=y,scenario=s,delay=D,n=nrow(te),
         n_unknown=sum(!valid_day(te$mean_greenup)),n_available=sum(a$eligible),
         n_deadline_pre=sum(pre),n_available_pre=sum(a$eligible&pre),
         baseline_mse=mean(base),gated_mse=mean(err),gain=mean(gain),
         pretarget_gain=mean(ifelse(pre,gain,0)),posttarget_gain=mean(ifelse(pre,0,gain)))
  }
}
annual <- do.call(rbind,rows)
stopifnot(nrow(annual)==44L)
set.seed(20261129L)
W <- t(replicate(10000L,tabulate(sample.int(length(years),length(years),replace=TRUE),nbins=length(years))))/length(years)
summary <- list()
for (s in c("calendar","stage")) for (D in delays) {
  x <- annual[annual$scenario==s&annual$delay==D,]
  stopifnot(identical(x$year,years))
  row <- data.frame(scenario=s,delay=D,n_years=nrow(x),n=sum(x$n),
                    n_unknown=sum(x$n_unknown),n_available=sum(x$n_available),
                    n_deadline_pre=sum(x$n_deadline_pre),n_available_pre=sum(x$n_available_pre),
                    baseline_mse=mean(x$baseline_mse),gated_mse=mean(x$gated_mse))
  for (nm in c("gain","pretarget_gain","posttarget_gain")) {
    row[[nm]] <- mean(x[[nm]])
    ci <- quantile(drop(W%*%x[[nm]]),c(.025,.975),names=FALSE)
    row[[paste0(nm,"_lo")]] <- ci[1]; row[[paste0(nm,"_hi")]] <- ci[2]
  }
  summary[[length(summary)+1L]] <- row
}
out <- do.call(rbind,summary)
stopifnot(nrow(out)==4L,all(abs(out$gain-out$pretarget_gain-out$posttarget_gain)<1e-9))
dir.create(args[2],recursive=TRUE,showWarnings=FALSE)
write.csv(annual,file.path(args[2],"radar_decision_gate_annual.csv"),row.names=FALSE)
write.csv(out,file.path(args[2],"radar_decision_gate_summary.csv"),row.names=FALSE)
cat("SOURCE CHECKS PASS: 833 / 828 / 827; historical q10/q50 counts 455/739.\n")
print(out,row.names=FALSE,digits=8)
cat("POST-OPEN: hypothetical calendar / retrospective q10, no animal choice or true latency.\n")
