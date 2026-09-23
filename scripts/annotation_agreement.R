install.packages("irr")
install.packages("irrCAC")
install.packages("readxl")
library(irr)
library(irrCAC)
library(readxl)

ana     <- read_excel("data/annotation_ana.xlsx")
jimin   <- read_excel("data/annotation_JIMINLEE.xlsx")
tatiana <- read_excel("data/annotation_tatiana.xlsx")

# Ambiguity
clean <- function(x) ifelse(grepl("^yes", tolower(trimws(x))), "YES", "NO")

unamb <- data.frame(
  ana     = clean(ana$unambiguous),
  jimin   = clean(jimin$unambiguous),
  tatiana = clean(tatiana$unambiguous)
)

agree(unamb)                  # unanimous agreement
kappam.fleiss(unamb)          # Fleiss' kappa, with z and p
gwet.ac1.raw(unamb)           # AC1, with standard error and 95% CI

kappa2(unamb[, c(1, 2)])      # ana vs jimin
kappa2(unamb[, c(1, 3)])      # ana vs tatiana
kappa2(unamb[, c(2, 3)])      # jimin vs tatiana

# Prominence
prom <- data.frame(ana$culturally_prominent, jimin$culturally_prominent)

agree(prom)
kappa2(prom)
gwet.ac1.raw(prom)