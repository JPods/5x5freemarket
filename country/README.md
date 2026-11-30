# Stage a project in Excel, bring it into WebClerk as a bundle

| Step | File | What it does |
|---|---|---|
| 1 | `project-staging-example.xlsx` | The workbook a person fills in: sheets `readme`, `project`, `action`, `lists` |
| 2 | `xlsx_to_bundle.py` | Turns the workbook into `project-staging-example.json` |
| 3 | `load_project_bundle.py` | Loads the JSON into WebClerk through the save door |

`make_example.py` rebuilds the example workbook.

## Rules of the workbook

- Column headings are WebClerk field names (`assigned_to`, `dt_deadline`). A dotted heading
  (`objective.summary`) is a nested leaf.
- `key` is the stager's own short name for a row. The loader keeps it on the record as the tag
  `key:<key>` and matches on it: a key already on a record changes that record, a new key makes
  one. A corrected workbook can be loaded again without making copies.
- `parent` on an action names another action's `key`. `parent` on a project names another
  project's `key`, in the same workbook or one already loaded. `project` on an action names its
  project's `key`; it may be blank when the workbook holds one project.
- A date is typed as a date and means 23:59:59 local time that day, stored as UTC milliseconds.
- `assigned_to` is a contact's email, staff or not; several are separated by `;`, the first is responsible.

## Run it

    python xlsx_to_bundle.py project-staging-example.xlsx --tz America/Chicago
    cd ~/code/WebClerk/app/backend
    BUNDLE=/full/path/project-staging-example.json venv/bin/python manage.py shell < /full/path/load_project_bundle.py
    # add APPLY=1 to keep the records; without it the load is a dry run and is rolled back

## The Country Package (2026-11-28)

The package is general: it names no country.

Numbers are addresses: cluster, project, step. `2.1.3` is cluster 2 (Financing), project 1
(Regulatory framework), step 3. The key is `CP` (Country Package) and the number (`CP-2.1.3`), and the
number leads each project's name and each step's text.

| Cluster | Projects |
|---|---|
| 1 Issues | 1.1 baseline, 1.2 solar budget, 1.3 energy storage, 1.4 mobility, 1.5 cargo, 1.6 clean water, 1.7 sewage, 1.8 communications, 1.9 lifeboats |
| 2 Financing | 2.1 regulatory framework, 2.2 MOU and franchise, 2.3 private financing |
| 3 Wealth | 3.1 localization, 3.2 sovereign wealth and refinancing |
| 4 Execution | 4.1 engineering and certification, 4.2 construction and operations |

`projects/0_country_package` holds the package (`CP-0`) and the four clusters; each project
has a workbook and the JSON made from it (`2.1_regulatory_framework`); `country-package` holds all
21 projects and 76 steps. No dates are set, so no time zone applies yet; give `--tz` when a country sets dates. The clusters group the work; they are not a
schedule. `group` on a project (Energy, Mobility, Water) is a label for the pictures only.

Because a number is an address, inserting or moving a row changes the keys after it. Write the
old and new keys to a JSON map and load with `REKEY=/path/map.json`: the records already loaded
are given their new keys before the load, so nothing is copied.

The scripts are in `~/Allie/examples/project-staging/`.

## Pictures of the steps

    python ~/Allie/examples/project-staging/make_svgs.py projects/country-package.json

writes `projects/svg/country-package.svg` (the sixteen projects on one page) and one page per
project (`CP-2.1.svg` ...), each step with who leads and the evidence or decision it needs.
They are made from the JSON, so run it again after the workbooks change. Green is government,
ochre is innovator, both is joint, the diamond is a security gate. Red and blue are not used:
in JPods tools they mean inbound and outbound.

## Notes beside the package

- `projects/reciprocal-bonds.md`: each party bonds its commitments; the government bond is forfeit
  if it changes the agreed rules (steps 2.1.3, 2.2.5, 2.2.6).
- `projects/environment.md`: the environmental standard and the steps that measure it.
- `projects/rights-of-way.md`: the 5X5 Standard for use of public ways, rejection, restoration and removal.
- `projects/safety_data.md`: the safety and cost figures behind step 2.1.2, with sources and a
  list of what is not yet sourced.

## The web pages (2026-11-29)

    python3 build_site.py

writes `index.html`, one page per project (`CP-2.1.html` ...), a page per note (`safety.html`,
`environment.html`, `rights-of-way.html`, `bonds.html`) and `resources.html` from
`projects/country-package.json`, the notes above and `site.json`. A link in a note is written
as the page sees it (`CP-2.1.html#CP-2.1.5`, `sources/...`).
Nothing is copied: the pages link to the workbooks and pictures in `projects/`. Run it again
after the package or a note changes; a link to a file that is not there stops the build.

| To change | Edit | Then |
|---|---|---|
| A project or step | its workbook, then `xlsx_to_bundle.py` and `make_svgs.py` | `build_site.py` |
| A note's page | its Markdown file in `projects/` | `build_site.py` |
| Add a page | a Markdown file in `projects/` and a line in `notes` in `site.json` | `build_site.py` |
| Home page words, resource links | `site.json` | `build_site.py` |
| Colours and layout | `style.css` | nothing |

To look at it: `python3 -m http.server 8080` in this folder, then open http://localhost:8080/.

## The questionnaire and the data sources (2026-11-29)

`questionnaire.html` asks a country what it already knows, in the four sectors (Issues, Financing,
Wealth, Execution), with the year and the source of each figure. From the answers it:

- calculates the fund a small sliver of the country's exports builds when saved every year;
- writes one prompt for the whole country, carrying the figures, the sources and the calculation;
- downloads the answers as a file, `country-data-<country>.json`.

The page runs in the browser alone. Nothing typed is sent anywhere.

| To change | Edit |
|---|---|
| The questions, the list of data sources, the fund settings (sliver, return, years) | `data-sources.json` |
| The one country prompt and the words on the page | `brief` and `questionnaire` in `site.json` |
| How the page behaves | `questionnaire.js` |

The same page serves a US city from `../city/` (`python3 build_site.py` there): it has its own `site.json` and `data-sources.json`, and copies `style.css` and `questionnaire.js` from here.

When a country or a city returns its file: `python3 add_country_data.py <file>`. It adds
the sources the country named to `data-sources.json`, marked unreviewed, and prints which questions
were left blank or answered without a source. The country's figures are not copied into this
folder: the site is public. Then run `python3 build_site.py`.
