# Native vs threaded async batch, kind

Runs: {'native': 3, 'threaded': 3}, clean: {'native': 3, 'threaded': 3}, path checks ok: True

Serial claim floor (median of serial claims 2..n, both arms): 0.04 (0.03-0.05) s

## Burst claims

| metric | native | threaded | verdict |
| :-- | --: | --: | :-- |
| acquire_p50_s | 0.85 (0.64-0.97) | 0.82 (0.66-0.90) | inside noise |
| ttfi_p50_s | 1.21 (0.87-1.25) | 1.39 (1.07-1.51) | inside noise |
| last_acquire_s | 1.58 (1.29-1.64) | 1.42 (1.34-1.77) | inside noise |
| claims_per_s | 98.71 (94.94-121.30) | 109.65 (87.93-116.48) | inside noise |
| cpu_ms_per_claim | 3.73 (3.65-3.75) | 6.82 (6.59-7.08) | native better |
| peak_threads | 4 (4-4) | 162 (162-163) | native better |
| peak_fds | 118 (115-134) | 231 (221-231) | native better |

## Exec, 160 concurrent workers

| metric | native | threaded | verdict |
| :-- | --: | --: | :-- |
| execs_per_s | 183.467 (180.000-203.133) | 176.667 (176.133-195.600) | inconclusive: cluster-bound, neither driver busy |
| latency_p50_s | 0.785 (0.761-0.817) | 0.783 (0.780-0.842) | inside noise |
| latency_p99_s | 2.760 (1.576-2.820) | 1.889 (1.824-2.902) | inside noise |
| cpu_ms_per_exec | 1.891 (1.862-1.913) | 3.880 (3.819-3.885) | native better |
| cpu_util | 0.351 (0.340-0.378) | 0.686 (0.683-0.747) | native better |
| peak_threads | 4 (4-4) | 168 (168-168) | native better |
| peak_fds | 240 (239-247) | 1724 (1238-1827) | native better |
| peak_rss_mb | 220.400 (198.700-253.800) | 268.500 (138.800-276.700) | inside noise |
| loop_lag_p99_s | 0.007 (0.006-0.007) | 0.004 (0.003-0.005) | threaded better |
| native / threaded execs/s | 1.04 | | |

## Exec, 640 concurrent workers

| metric | native | threaded | verdict |
| :-- | --: | --: | :-- |
| execs_per_s | 156.533 (144.200-165.733) | 148.867 (119.400-174.533) | inconclusive: cluster-bound, neither driver busy |
| latency_p50_s | 3.921 (3.164-3.980) | 3.565 (3.219-4.417) | inside noise |
| latency_p99_s | 5.848 (5.273-8.420) | 6.304 (4.845-6.651) | inside noise |
| cpu_ms_per_exec | 2.073 (1.933-2.225) | 3.663 (3.600-3.873) | native better |
| cpu_util | 0.321 (0.320-0.325) | 0.545 (0.462-0.628) | native better |
| peak_threads | 4 (4-4) | 648 (648-648) | native better |
| peak_fds | 736 (725-747) | 4482 (3966-4721) | native better |
| peak_rss_mb | 428.900 (399.500-445.900) | 354.300 (290.200-395.100) | threaded better |
| loop_lag_p99_s | 0.007 (0.006-0.011) | 0.003 (0.003-0.003) | threaded better |
| native / threaded execs/s | 1.05 | | |

## Exec, 1280 concurrent workers

| metric | native | threaded | verdict |
| :-- | --: | --: | :-- |
| execs_per_s | 117.867 (81.733-118.000) | 65.133 (41.333-95.467) | inside noise |
| latency_p50_s | 7.126 (6.552-8.286) | 9.389 (6.846-11.775) | inside noise |
| latency_p99_s | 14.520 (10.358-14.661) | 17.337 (14.665-20.611) | native better |
| cpu_ms_per_exec | 2.119 (1.977-2.549) | 5.311 (4.122-6.307) | native better |
| cpu_util | 0.233 (0.208-0.250) | 0.394 (0.220-0.413) | inside noise |
| peak_threads | 4 (4-4) | 1288 (1287-1288) | native better |
| peak_fds | 1474 (1425-1566) | 3863 (3064-4532) | native better |
| peak_rss_mb | 427.000 (411.500-478.800) | 422.800 (373.400-455.700) | inside noise |
| loop_lag_p99_s | 0.011 (0.008-0.020) | 0.005 (0.003-0.009) | inside noise |
| native / threaded execs/s | 1.81 | | |

Exec plateau (top level / next level, execs/s): {'native': 0.7529812606473594, 'threaded': 0.4375279892521272}

Leaks: {'native': {'claims_left': 0, 'leases_left': 0, 'pool_threads_left': 0}, 'threaded': {'claims_left': 0, 'leases_left': 0, 'pool_threads_left': 0}}

```json
{
  "burst": {
    "acquire_p50_s": {
      "native": {
        "max": 0.9732113329228014,
        "median": 0.8484074582811445,
        "min": 0.6444827294908464,
        "n": 3
      },
      "threaded": {
        "max": 0.8991326668765396,
        "median": 0.8182305409573019,
        "min": 0.6596169581171125,
        "n": 3
      },
      "verdict": "inside noise"
    },
    "claims_per_s": {
      "native": {
        "max": 121.29984444908146,
        "median": 98.71355463244673,
        "min": 94.944607896943,
        "n": 3
      },
      "threaded": {
        "max": 116.48415718298463,
        "median": 109.64904258478423,
        "min": 87.92873713742827,
        "n": 3
      },
      "verdict": "inside noise"
    },
    "cpu_ms_per_claim": {
      "native": {
        "max": 3.7476410256410246,
        "median": 3.733878205128206,
        "min": 3.650685897435897,
        "n": 3
      },
      "threaded": {
        "max": 7.075326923076925,
        "median": 6.8240384615384615,
        "min": 6.593826923076922,
        "n": 3
      },
      "verdict": "native better"
    },
    "last_acquire_s": {
      "native": {
        "max": 1.6430632919073105,
        "median": 1.5803300831466913,
        "min": 1.2860692501999438,
        "n": 3
      },
      "threaded": {
        "max": 1.7741640000604093,
        "median": 1.4227210409007967,
        "min": 1.3392379167489707,
        "n": 3
      },
      "verdict": "inside noise"
    },
    "peak_fds": {
      "native": {
        "max": 134,
        "median": 118,
        "min": 115,
        "n": 3
      },
      "threaded": {
        "max": 231,
        "median": 231,
        "min": 221,
        "n": 3
      },
      "verdict": "native better"
    },
    "peak_threads": {
      "native": {
        "max": 4,
        "median": 4,
        "min": 4,
        "n": 3
      },
      "threaded": {
        "max": 163,
        "median": 162,
        "min": 162,
        "n": 3
      },
      "verdict": "native better"
    },
    "ttfi_p50_s": {
      "native": {
        "max": 1.250442770542577,
        "median": 1.2105986452661455,
        "min": 0.8709775418974459,
        "n": 3
      },
      "threaded": {
        "max": 1.5066198748536408,
        "median": 1.3913336037658155,
        "min": 1.0662928123492748,
        "n": 3
      },
      "verdict": "inside noise"
    }
  },
  "clean_runs": {
    "native": 3,
    "threaded": 3
  },
  "exec": {
    "1280": {
      "cpu_ms_per_exec": {
        "native": {
          "max": 2.5494029363784674,
          "median": 2.1186225988700573,
          "min": 1.9769671945701361,
          "n": 3
        },
        "threaded": {
          "max": 6.306966223132038,
          "median": 5.310670967741939,
          "min": 4.121850558659218,
          "n": 3
        },
        "verdict": "native better"
      },
      "cpu_util": {
        "native": {
          "max": 0.24999814442387888,
          "median": 0.23301917866664237,
          "min": 0.20837616629601569,
          "n": 3
        },
        "threaded": {
          "max": 0.4125375881599763,
          "median": 0.39350110847203673,
          "min": 0.21951360227733777,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "execs_per_s": {
        "native": {
          "max": 118.0,
          "median": 117.86666666666666,
          "min": 81.73333333333333,
          "n": 3
        },
        "threaded": {
          "max": 95.46666666666667,
          "median": 65.13333333333334,
          "min": 41.333333333333336,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "latency_p50_s": {
        "native": {
          "max": 8.286345458589494,
          "median": 7.125712166540325,
          "min": 6.552276145899668,
          "n": 3
        },
        "threaded": {
          "max": 11.7753492500633,
          "median": 9.388895916752517,
          "min": 6.846303208498284,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "latency_p99_s": {
        "native": {
          "max": 14.66060457273852,
          "median": 14.519905633879823,
          "min": 10.35765934543218,
          "n": 3
        },
        "threaded": {
          "max": 20.610856453669253,
          "median": 17.337450032941998,
          "min": 14.665313429064119,
          "n": 3
        },
        "verdict": "native better"
      },
      "loop_lag_p99_s": {
        "native": {
          "max": 0.019612057521007815,
          "median": 0.010557790249586058,
          "min": 0.008011080701835488,
          "n": 3
        },
        "threaded": {
          "max": 0.009433291363529939,
          "median": 0.005233564032241713,
          "min": 0.002638281001709441,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "peak_fds": {
        "native": {
          "max": 1566,
          "median": 1474,
          "min": 1425,
          "n": 3
        },
        "threaded": {
          "max": 4532,
          "median": 3863,
          "min": 3064,
          "n": 3
        },
        "verdict": "native better"
      },
      "peak_rss_mb": {
        "native": {
          "max": 478.8,
          "median": 427.0,
          "min": 411.5,
          "n": 3
        },
        "threaded": {
          "max": 455.7,
          "median": 422.8,
          "min": 373.4,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "peak_threads": {
        "native": {
          "max": 4,
          "median": 4,
          "min": 4,
          "n": 3
        },
        "threaded": {
          "max": 1288,
          "median": 1288,
          "min": 1287,
          "n": 3
        },
        "verdict": "native better"
      },
      "rate_ratio_native_over_threaded": 1.809621289662231
    },
    "160": {
      "cpu_ms_per_exec": {
        "native": {
          "max": 1.9134781976744182,
          "median": 1.8909359259259255,
          "min": 1.862158516573679,
          "n": 3
        },
        "threaded": {
          "max": 3.8849584905660377,
          "median": 3.879540878122635,
          "min": 3.8186090661213363,
          "n": 3
        },
        "verdict": "native better"
      },
      "cpu_util": {
        "native": {
          "max": 0.37827296560129675,
          "median": 0.3510445794515142,
          "min": 0.3403864456748445,
          "n": 3
        },
        "threaded": {
          "max": 0.7469232612800468,
          "median": 0.6860844702151522,
          "min": 0.6833432214254276,
          "n": 3
        },
        "verdict": "native better"
      },
      "execs_per_s": {
        "native": {
          "max": 203.13333333333333,
          "median": 183.46666666666667,
          "min": 180.0,
          "n": 3
        },
        "threaded": {
          "max": 195.6,
          "median": 176.66666666666666,
          "min": 176.13333333333333,
          "n": 3
        },
        "verdict": "inconclusive: cluster-bound, neither driver busy"
      },
      "latency_p50_s": {
        "native": {
          "max": 0.8174855837132782,
          "median": 0.7850182084366679,
          "min": 0.7606965000741184,
          "n": 3
        },
        "threaded": {
          "max": 0.8423277703113854,
          "median": 0.7828393958043307,
          "min": 0.7798379380255938,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "latency_p99_s": {
        "native": {
          "max": 2.81964213100262,
          "median": 2.7601819204911604,
          "min": 1.5755799879226833,
          "n": 3
        },
        "threaded": {
          "max": 2.9019229186372835,
          "median": 1.8891321992687895,
          "min": 1.82366368255578,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "loop_lag_p99_s": {
        "native": {
          "max": 0.007436966355890029,
          "median": 0.0067249458702280645,
          "min": 0.006324055190198123,
          "n": 3
        },
        "threaded": {
          "max": 0.00509085050318396,
          "median": 0.0035611250530928366,
          "min": 0.0030017612315713918,
          "n": 3
        },
        "verdict": "threaded better"
      },
      "peak_fds": {
        "native": {
          "max": 247,
          "median": 240,
          "min": 239,
          "n": 3
        },
        "threaded": {
          "max": 1827,
          "median": 1724,
          "min": 1238,
          "n": 3
        },
        "verdict": "native better"
      },
      "peak_rss_mb": {
        "native": {
          "max": 253.8,
          "median": 220.4,
          "min": 198.7,
          "n": 3
        },
        "threaded": {
          "max": 276.7,
          "median": 268.5,
          "min": 138.8,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "peak_threads": {
        "native": {
          "max": 4,
          "median": 4,
          "min": 4,
          "n": 3
        },
        "threaded": {
          "max": 168,
          "median": 168,
          "min": 168,
          "n": 3
        },
        "verdict": "native better"
      },
      "rate_ratio_native_over_threaded": 1.038490566037736
    },
    "640": {
      "cpu_ms_per_exec": {
        "native": {
          "max": 2.225356911696717,
          "median": 2.0731022146507665,
          "min": 1.9330595333869671,
          "n": 3
        },
        "threaded": {
          "max": 3.8725745393634834,
          "median": 3.6629386475593377,
          "min": 3.6004022154316284,
          "n": 3
        },
        "verdict": "native better"
      },
      "cpu_util": {
        "native": {
          "max": 0.3245098145382579,
          "median": 0.3209232254165758,
          "min": 0.320484188432327,
          "n": 3
        },
        "threaded": {
          "max": 0.6283558743128372,
          "median": 0.5452737218854935,
          "min": 0.4623962637285592,
          "n": 3
        },
        "verdict": "native better"
      },
      "execs_per_s": {
        "native": {
          "max": 165.73333333333332,
          "median": 156.53333333333333,
          "min": 144.2,
          "n": 3
        },
        "threaded": {
          "max": 174.53333333333333,
          "median": 148.86666666666667,
          "min": 119.4,
          "n": 3
        },
        "verdict": "inconclusive: cluster-bound, neither driver busy"
      },
      "latency_p50_s": {
        "native": {
          "max": 3.979869063012302,
          "median": 3.920683625154197,
          "min": 3.163883188040927,
          "n": 3
        },
        "threaded": {
          "max": 4.416907750070095,
          "median": 3.564828250091523,
          "min": 3.2190556875430048,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "latency_p99_s": {
        "native": {
          "max": 8.419895723462105,
          "median": 5.847888370556758,
          "min": 5.272589473258705,
          "n": 3
        },
        "threaded": {
          "max": 6.65068557485938,
          "median": 6.304351499900214,
          "min": 4.845087278624996,
          "n": 3
        },
        "verdict": "inside noise"
      },
      "loop_lag_p99_s": {
        "native": {
          "max": 0.010897907717153432,
          "median": 0.00698577902745456,
          "min": 0.006319917673245072,
          "n": 3
        },
        "threaded": {
          "max": 0.0031207814998924716,
          "median": 0.002804834349080918,
          "min": 0.0025553150940686334,
          "n": 3
        },
        "verdict": "threaded better"
      },
      "peak_fds": {
        "native": {
          "max": 747,
          "median": 736,
          "min": 725,
          "n": 3
        },
        "threaded": {
          "max": 4721,
          "median": 4482,
          "min": 3966,
          "n": 3
        },
        "verdict": "native better"
      },
      "peak_rss_mb": {
        "native": {
          "max": 445.9,
          "median": 428.9,
          "min": 399.5,
          "n": 3
        },
        "threaded": {
          "max": 395.1,
          "median": 354.3,
          "min": 290.2,
          "n": 3
        },
        "verdict": "threaded better"
      },
      "peak_threads": {
        "native": {
          "max": 4,
          "median": 4,
          "min": 4,
          "n": 3
        },
        "threaded": {
          "max": 648,
          "median": 648,
          "min": 648,
          "n": 3
        },
        "verdict": "native better"
      },
      "rate_ratio_native_over_threaded": 1.051500223914017
    }
  },
  "exec_plateau": {
    "native": 0.7529812606473594,
    "threaded": 0.4375279892521272
  },
  "leaks": {
    "native": {
      "claims_left": 0,
      "leases_left": 0,
      "pool_threads_left": 0
    },
    "threaded": {
      "claims_left": 0,
      "leases_left": 0,
      "pool_threads_left": 0
    }
  },
  "path_checks_ok": true,
  "runs": {
    "native": 3,
    "threaded": 3
  },
  "serial_floor_s": {
    "max": 0.047891249880194664,
    "median": 0.03598670824430883,
    "min": 0.03239258285611868,
    "n": 6
  }
}
```
