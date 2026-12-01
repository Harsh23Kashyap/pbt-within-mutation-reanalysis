"""Numbers printed in Ravi and Coblenz (OOPSLA 2025), transcribed from the paper for comparison only."""

# Table 2, page 412:19: project -> (Total Tests, Percent PBT, Mut. Found by Unit Tests, Mut. Found by PBT, Total Mut. Found)
TABLE2 = {
    "buku": (1169, 0.09, 20, 0, 20),
    "Harmonbot": (107, 37.0, 1, 1, 2),
    "habitipy": (15, 6.7, 12, 10, 16),
    "hyperdome": (15, 53.0, 8, 7, 9),
    "anonlink": (9058, 0.19, 21, 51, 63),
    "argon2-cffi": (75, 2.7, 55, 8, 55),
    "clkhash": (141, 8.5, 57, 4, 58),
    "cryptoconditions": (425, 1.2, 57, 3, 60),
    "eth-keys": (62, 15.0, 27, 17, 34),
    "elm-ops-tooling": (6, 17.0, 27, 13, 34),
    "hissp": (53, 9.4, 8, 0, 8),
    "attrs": (1330, 2.0, 45, 9, 47),
    "datatyping": (38, 45.0, 15, 50, 52),
    "dataclasses-json": (328, 0.30, 47, 0, 47),
    "chocolate": (128, 2.3, 25, 18, 28),
    "dsntnn": (36, 2.8, 94, 0, 94),
    "fklearn": (172, 0.58, 42, 0, 42),
    "aiosmtplib": (358, 2.2, 34, 1, 34),
    "framewirc": (136, 0.74, 37, 8, 37),
    "h2": (1434, 1.1, 37, 8, 38),
    "hpack": (499, 0.80, 9, 29, 32),
    "dvrip": (125, 54.0, 18, 6, 20),
    "BIGSI": (28, 3.6, 3, 0, 3),
    "cdflib": (60, 5.0, 31, 5, 32),
    "forgi": (561, 0.71, 19, 0, 19),
    "Ciw": (330, 6.1, 75, 1, 76),
    "ExoData": (182, 0.55, 47, 11, 53),
    "datacube-core": (941, 0.43, 0, 0, 0),
    "fuzzywuzzy": (71, 2.8, 27, 69, 71),
    "cyberpandas": (105, 0.95, 26, 0, 26),
    "dpath-python": (79, 19.0, 52, 13, 53),
    "hyperlink": (115, 7.0, 51, 43, 68),
    "cloudformation-cli-python-plugin": (159, 5.7, 45, 8, 53),
    "dc_stat_think": (26, 61.5, 22, 32, 41),
    "chalice": (1419, 0.21, 62, 0, 62),
    "chopsticks": (38, 2.6, 96, 2, 96),
    "barva": (2, 50.0, 2, 1, 3),
    "corrscope": (310, 1.3, 11, 1, 11),
    "geovoronoi": (43, 7.0, 36, 42, 48),
    "glue": (1393, 0.07, 64, 0, 64),
}

# Fig. 21 and Section 5.1, page 412:20.
FIG21 = {"unit_caught": 4671, "unit_not_caught": 1904239, "pbt_caught": 892, "pbt_not_caught": 7103}
N_REPORTED = 1916905
CHI2_UNIT_VS_PBT = 5015.334
UNIT_OR = 0.019
CHI2_WITH_COVERAGE = 5479.835
PBT_OR_WITH_COVERAGE = 51.91
COVERAGE_EQUATION = {"intercept": -2.34, "pbt": 1.97, "coverage": -0.02}

# Table 4 odds ratios, page 412:21 (also in the artifact's mut_stats.csv).
TABLE4_OR = {
    "roundtrip": 13.02, "partial_roundtrip": 13.55, "commutative": 14.60, "const_eq": 10.34,
    "gen_val_bounds": 0.0, "const_bounds": 12.46, "gen_val_neq": 0.0, "const_neq": 6.12,
    "typecheck": 19.44, "inclusion": 36.42, "const_inclusion": 1.14, "exception": 112.76,
}
