# measured-samples

Anonymous raw data and scripts behind three small measurements from 2 December 2026. No product or book is named: some rows show weak points, and those belong to the maintainers first.

| File | One row is | How it was drawn |
|---|---|---|
| `plugin_zips.csv` | one WordPress.org plugin ZIP | 80 at random (seed 2706) from 1,713 plugins with 1,000 to under 100,000 installs, updated in 2026, whose listing mentions a Pro or premium version |
| `epubs.csv` | one open-access EPUB | up to 3 per publisher (seed 2706) with a direct link in the Thoth API; 63 links drawn, 37 gave a readable EPUB, 15 publishers |
| `old_plugins_php85.csv` | one WordPress.org plugin | 100 at random (seed 2706) from 556 plugins with 1,000+ installs and no update since 2020; 99 had PHP files to read |

## Results

`python3 summarize.py` recomputes this table from the CSV files.

| Measure | Result |
|---|---|
| ZIPs with a composer manifest | 11 of 80 |
| ZIPs with at least one version read | 39 of 80 |
| ZIPs with a version that has an advisory | 21 of 80 (26 %, 95 % interval 18 to 37 %) |
| of these, found in a composer manifest | 0 |
| same, only plugins with 5,000+ installs | 17 of 46 |
| ZIPs flagged by the retire.js rules | 21 of 80 |
| flagged by both | 18 |
| EPUBs without accessibility metadata | 23 of 37 (62 %, 95 % interval 46 to 76 %) |
| same, published since July 2025 | 4 of 13 |
| EPUBs with 3+ images, at least half empty, useless or missing | 16 of 36 |
| same, only useless or missing | 10 of 36 |
| images in all EPUBs | 1811 |
| old plugins that do not compile or call a removed function (PHP 8.5) | 5 of 99 (5 %, 95 % interval 2 to 11 %) |

## How to repeat it

1. `count_plugins.py` reads the WordPress.org plugin API and writes `src/wp2.json`.
2. `sample_plugin_zips.py 80` draws the sample, reads the ZIPs and asks [OSV](https://osv.dev).
3. `compare_retire_rules.py` runs the [retire.js](https://github.com/RetireJS/retire.js) rules over the same ZIPs. Save its `repository/jsrepository-v4.json` as `src/jsrepo.json` first.
4. `sample_epubs.py` reads the [Thoth API](https://api.thoth.pub/graphiql) and the linked EPUB files. The image columns in `epubs.csv` come from [epub-alt-report](https://github.com/cueqzapper/haibike-nova-epub-alt-report).
5. `sample_old_plugins.py` needs PHP 8.5 and checks files with `php -l` and the PHP tokenizer. Plugin code is never run.

Plugins and advisories change every day, so a new run draws other plugins and gives slightly different numbers.

## What the numbers do not say

- An advisory for a version does not mean the plugin can be attacked.
- No version read does not mean clean. Minified files often hide the version.
- An empty image description is right for decoration. Images marked as decorative are counted apart.
- A plugin that compiles can still fail at run time.
- The samples are small and stand only for the groups they were drawn from.

MIT licence for the scripts, CC0 for the CSV files.
