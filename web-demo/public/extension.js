// Generated from product/validation/extension/results.json by views.py.
export default {
  "title": "Do the same two sites work on a walking network?",
  "answer": "With 30 minutes at 5 km/h, modeled coverage in Suffolk County fell from 49.94% by radius to 35.74% on foot at the same sites. Choosing two new sites recovered 3.85 percentage points but lost coverage in 10 tracts.",
  "metric": "Estimated transportation hardship covered (%)",
  "unit": "%",
  "digits": 2,
  "method": "We held the two original locations fixed, then searched 24,531 pairs again using directed paths from 222 tract centers on OpenStreetMap. Each plan uses the same CDC PLACES demand estimates and unlimited capacity. We repeated the comparison at 3 and 4 km/h and tested long connections to the network.",
  "boundary": "Speeds are assumed. Routes use mapped paths and road segments with straight connections. The model lacks crossing delays, doorways and observed travel times.",
  "source": "© OpenStreetMap contributors (ODbL), Geofabrik and CDC PLACES",
  "sourceUrl": "https://download.geofabrik.de/north-america/us/massachusetts.html",
  "key": "civic",
  "tag": "222 tracts",
  "teaser": "Moving two sites raised 30-minute walking coverage from 35.74% to 39.59%.",
  "action": "Trace walks",
  "filter": "Measure",
  "code": "https://github.com/limingrui679-design/civicdecision-os/tree/main/product/validation/extension",
  "views": [
    {
      "name": "30 min · 5 km/h",
      "note": "The first two estimates use the same sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          49.939112,
          "89 tracts. Priority group coverage 72.37%."
        ],
        [
          "Same sites on foot",
          35.741006,
          "62 tracts. Priority group coverage 50.00%."
        ],
        [
          "New sites on foot",
          39.59349,
          "65 tracts. Priority group coverage 64.27%."
        ]
      ],
      "metric": "Estimated transportation hardship covered (%)",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Overall · 3 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          27.411146,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "Same sites on foot",
          16.812665,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "New sites on foot",
          19.885244,
          "Site tracts 25025010405 and 25025091800."
        ],
        [
          "Original sites",
          15.509153,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Overall coverage at 3 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Priority group · 3 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          46.967079,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "Same sites on foot",
          30.088215,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "New sites on foot",
          37.473817,
          "Site tracts 25025010405 and 25025091800."
        ],
        [
          "Original sites",
          24.748793,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Priority group coverage at 3 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Other tracts · 3 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          13.479583,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "Same sites on foot",
          7.35522,
          "Site tracts 25025010405 and 25025090300."
        ],
        [
          "New sites on foot",
          7.35522,
          "Site tracts 25025010405 and 25025091800."
        ],
        [
          "Original sites",
          8.926873,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Other tracts coverage at 3 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Overall · 4 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          39.408467,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "Same sites on foot",
          27.109557,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "New sites on foot",
          28.952169,
          "Site tracts 25025010500 and 25025082000."
        ],
        [
          "Original sites",
          24.418047,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Overall coverage at 4 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Priority group · 4 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          63.891697,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "Same sites on foot",
          46.231171,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "New sites on foot",
          44.644008,
          "Site tracts 25025010500 and 25025082000."
        ],
        [
          "Original sites",
          38.297938,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Priority group coverage at 4 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Other tracts · 4 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. The last row keeps the original 5 km/h radius sites. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          21.966719,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "Same sites on foot",
          13.487402,
          "Site tracts 25025080601 and 25025091700."
        ],
        [
          "New sites on foot",
          17.773371,
          "Site tracts 25025010500 and 25025082000."
        ],
        [
          "Original sites",
          14.530073,
          "Site tracts 25025070901 and 25025092300."
        ]
      ],
      "metric": "Other tracts coverage at 4 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Priority group · 5 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          72.3704,
          "Site tracts 25025070901 and 25025092300."
        ],
        [
          "Same sites on foot",
          49.998083,
          "Site tracts 25025070901 and 25025092300."
        ],
        [
          "New sites on foot",
          64.274088,
          "Site tracts 25025080601 and 25025091900."
        ]
      ],
      "metric": "Priority group coverage at 5 km/h",
      "unit": "%",
      "digits": 2
    },
    {
      "name": "Other tracts · 5 km/h",
      "note": "Walk for 30 minutes to sites chosen by radius or by street distance. Routes © OpenStreetMap contributors.",
      "rows": [
        [
          "Radius estimate",
          33.95916,
          "Site tracts 25025070901 and 25025092300."
        ],
        [
          "Same sites on foot",
          25.584326,
          "Site tracts 25025070901 and 25025092300."
        ],
        [
          "New sites on foot",
          22.011138,
          "Site tracts 25025080601 and 25025091900."
        ]
      ],
      "metric": "Other tracts coverage at 5 km/h",
      "unit": "%",
      "digits": 2
    }
  ]
};
