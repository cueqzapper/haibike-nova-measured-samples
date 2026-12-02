"""Recomputes every number in README.md from the three CSV files."""
import csv, math, os
H = os.path.dirname(os.path.abspath(__file__))
def rd(n): return [{k: (int(v) if v.isdigit() else v) for k, v in r.items()} for r in csv.DictReader(open(os.path.join(H, n)))]
def ci(k, n, z=1.96):
    p = k / n; c = (p + z*z/2/n) / (1 + z*z/n); d = z * math.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n)
    return f"{k} of {n} ({100*k/n:.0f} %, 95 % interval {100*(c-d):.0f} to {100*(c+d):.0f} %)"
def main():
    z = rd("plugin_zips.csv"); adv = [r for r in z if r["versions_with_advisory_js"] or r["versions_with_advisory_composer"]]; ret = [r for r in z if r["retire_rules_versions_flagged"]]; big = [r for r in z if r["group"] == "5000_or_more"]
    e = rd("epubs.csv"); no = [r for r in e if not r["metadata_fields"]]; new = [r for r in e if r["published"] == "2025-07_or_later"]; im = [r for r in e if r["images"] >= 3]
    o = rd("old_plugins_php85.csv"); br = [r for r in o if r["files_that_do_not_compile"] or r["removed_functions_called"]]
    return {
      "ZIPs with a composer manifest": f'{sum(r["composer_manifest"] for r in z)} of {len(z)}',
      "ZIPs with at least one version read": f'{sum(r["versions_read"] > 0 for r in z)} of {len(z)}',
      "ZIPs with a version that has an advisory": ci(len(adv), len(z)),
      "of these, found in a composer manifest": str(sum(r["versions_with_advisory_composer"] > 0 for r in adv)),
      "same, only plugins with 5,000+ installs": f'{sum(r in adv for r in big)} of {len(big)}',
      "ZIPs flagged by the retire.js rules": f"{len(ret)} of {len(z)}",
      "flagged by both": str(sum(bool(r["retire_rules_versions_flagged"]) for r in adv)),
      "EPUBs without accessibility metadata": ci(len(no), len(e)),
      "same, published since July 2025": f"{sum(r in no for r in new)} of {len(new)}",
      "EPUBs with 3+ images, at least half empty, useless or missing": f'{sum((r["empty"]+r["useless"]+r["missing"])*2 >= r["images"] for r in im)} of {len(im)}',
      "same, only useless or missing": f'{sum((r["useless"]+r["missing"])*2 >= r["images"] for r in im)} of {len(im)}',
      "images in all EPUBs": str(sum(r["images"] for r in e)),
      "old plugins that do not compile or call a removed function (PHP 8.5)": ci(len(br), len(o))}
if __name__ == "__main__":
    for k, v in main().items(): print(f"| {k} | {v} |")
