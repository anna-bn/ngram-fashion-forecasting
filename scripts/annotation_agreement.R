install.packages("irr")
install.packages("irrCAC")
install.packages("readxl")
library(irr)
library(irrCAC)
library(readxl)

ann_a <- read_excel("data/annotation_A.xlsx")
ann_b <- read_excel("data/annotation_B.xlsx")
ann_c <- read_excel("data/annotation_C.xlsx")

# Ambiguity
clean <- function(x) ifelse(grepl("^yes", tolower(trimws(x))), "YES", "NO")

unamb <- data.frame(
  a = clean(ann_a$unambiguous),
  b = clean(ann_b$unambiguous),
  c = clean(ann_c$unambiguous)
)

agree(unamb)                  # unanimous agreement
kappam.fleiss(unamb)          # Fleiss' kappa, with z and p
gwet.ac1.raw(unamb)           # AC1, with standard error and 95% CI

kappa2(unamb[, c(1, 2)])      # A vs B
kappa2(unamb[, c(1, 3)])      # A vs C
kappa2(unamb[, c(2, 3)])      # B vs C

# Prominence (Annotators A and B)
prom <- data.frame(ann_a$culturally_prominent, ann_b$culturally_prominent)

agree(prom)
kappa2(prom)
gwet.ac1.raw(prom)