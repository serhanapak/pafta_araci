# Release checklist for search and citation

Run these checks for every release. Keep the published version visible until its replacement is available.

## Establish the release facts

- [ ] Compare the approved tag and package version with `git rev-parse 'TAG^{}'` and `pyproject.toml`. Verify the public GitHub release URL, publication date, prerelease flag, supported packages and checksums.
- [ ] Compare the release source with the claims about drawing formats, reader dependencies, platforms, languages and limitations. Keep experimental profiles clearly identified.
- [ ] Run the tagged test suite and the demo subset separately. Record the commit, environment, command, passes, failures, expected failures and excluded tests. Attribute results to the exact suite. Do not infer field accuracy or institutional endorsement.
- [ ] Review the [Awesome AECO entry](https://awesome-aeco.org/tools/structural-cad-analyzer/) and [badge instructions](https://awesome-aeco.org/brand/).

## Synchronize the public files

- [ ] Update both READMEs, CITATION.cff, codemeta.json, website/llms.txt, citation examples, download links and release-specific license links in all three languages. Preserve historical versions in dated records.
- [ ] Update softwareVersion and downloadUrl on all pages. Keep one stable Person identifier for Uğur Serhan Apak. Reconfirm the university and field with the author before changing the profile.
- [ ] Check all canonical and alternate URLs, page titles, descriptions, Open Graph preview images, visible author links and screenshot privacy. Update website/sitemap.xml and the sitemap reference in website/robots.txt after URL changes.
- [ ] Run `python3.12 tools/check_pages.py`, `git diff --check` and preview a fresh build using `python3.12 tools/check_pages.py --output /tmp/sca-preview/pafta_araci` followed by `python3.12 -m http.server 8000 --bind 127.0.0.1 --directory /tmp/sca-preview`. Visit /pafta_araci/ and test mobile navigation.
- [ ] Validate the published HTML with [Schema Markup Validator](https://validator.schema.org/) and [Rich Results Test](https://search.google.com/test/rich-results). Never add fabricated ratings, reviews or credentials.
- [ ] Verify [Uğur Serhan Apak’s ORCID](https://orcid.org/0009-0004-6143-4635) across both READMEs, CITATION.cff, CodeMeta, llms.txt, visible profiles and JSON-LD. Add a software DOI only after an actual deposit has been published and its landing page verified.

## Approved publication and ownership

- [ ] Keep the existing Pages source, the root of the gh-pages branch. Merging documentation into main does not update this source. Obtain separate approval before publishing. Compare the prepared output with gh-pages and preserve all verification files.
- [ ] Keep the Google verification HTML file at the project root. Confirm its public content before and after publication. For [Search Console](https://search.google.com/search-console/), use the URL-prefix property https://serhanapak.github.io/pafta_araci/ and the sitemap https://serhanapak.github.io/pafta_araci/sitemap.xml. The project-level robots.txt documents the location. Only the host-root robots.txt controls crawling.
- [ ] Check the sitemap response, XML schema and all listed pages. If retrieval fails, record the detailed error and last read time before changing anything. A live URL test checks access at test time. It does not confirm sitemap processing.
- [ ] In [Bing Webmaster Tools](https://www.bing.com/webmasters/), import the verified property or use the assigned verification method. Preserve the public IndexNow file. Its contents must equal its filename without the extension. Use its full project-scoped keyLocation for notifications. This file alone does not establish Bing Webmaster Tools ownership.
- [ ] For optional HTML tags supply GOOGLE_SITE_VERIFICATION or BING_SITE_VERIFICATION as environment variables when building with --output. Use only the public content values. Confirm the generated homepage contains the expected tag. No values are required for file-based verification.
- [ ] The manual Project Pages workflow is an alternative only if a switch to GitHub Actions is explicitly approved. It reads the corresponding repository variables. Do not switch publishers or run deployment as part of a metadata review.
- [ ] Log the deployed commit, date, ownership state, indexing warnings and rollback target. Check coverage after publication. Discovery and ranking are not guaranteed.

[GitHub Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [Ownership verification](https://support.google.com/webmasters/answer/9008080) · [Google sitemap diagnostics](https://support.google.com/webmasters/answer/7451001) · [IndexNow](https://www.indexnow.org/documentation)
