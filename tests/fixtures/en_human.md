# Technical SEO audit: what we check first, and why

The last audit we shipped, in November 2026, covered a Shopify store with 1,840 pages. Three problems explained half of the unindexed URLs on their own. None of them had anything to do with keywords.

## Internal 404s before everything else

Search Console listed 212. Thirty-seven of those still got links from the menu or the footer, so roughly one Googlebot visit in six ended in a dead end. We fixed the links at the source instead of stacking redirects.

Why not redirects? Because a redirect treats the symptom. The broken link stays in the template and comes back with the next theme update.

## Canonicals that contradict each other

Product pages pointed to a colour variant. Google ended up choosing on its own, and it chose wrong. Screaming Frog catches this in ten minutes and a client never sees it, because the page renders fine.

## Speed, measured on the pages that matter

You often read that a site should load in under two seconds. On this job the home page passed. Collection pages took 4.1 s on mobile because a carousel loaded every slide up front. Deferring three scripts fixed it.

The rest of the audit (structured data, internal links, hreflang) could wait. Honestly, shipping an 80-item plan would have been pointless when three fixes unblocked indexing.

If you only open one report this week, make it the unindexed pages report. Sort by reason and count. The number tells you where to start.
