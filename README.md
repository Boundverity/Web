# Boundverity website

Static HTML, CSS and JavaScript for Boundverity Technologies Ltd, https://boundverity.com.

## Pages

- `index.html`: automation-first homepage, services, illustrative workflows, director and team overview, FAQ, three-step discovery questionnaire.
- `ai-automation.html`, `ai-security.html`, `ai-governance.html`: dedicated service pages.
- `booking.html`: no-index confirmation/booking handoff for non-JavaScript submissions.
- `privacy.html`, `terms.html`, `404.html`: legal and error pages.
- `assets/site.css`, `assets/site.js`: shared design and interactions.
- `assets/muhammed-colley.jpg`: director profile photo.
- `logo-mark.png`: small transparent logo for the header and footer. `logo.png` is the full-size version, used in search data.
- `sitemap.xml`, `robots.txt`, `CNAME`: crawl and deployment configuration.

## Preview (does not affect the live website)

```sh
python3 -m http.server 8000
```

Open http://localhost:8000 in a browser. Do not submit actual personal details in a development preview. The browser tests intercept the form POST; they do not send real enquiries or make reservations.

## Tests

```sh
python -m pip install playwright lxml
python -m playwright install --with-deps chromium
python tests/test_site.py
```

A separate static check can run without a browser: `python tests/check_static.py`. Check mobile Safari and Firefox manually before publishing.

## Requirements before making the review branch live

- Confirm the director has approved the bio, and verify all company and contact details.
- Set the existing Cal.com event's minimum booking notice to **24 hours** and verify no nearer slots are bookable. The website invites visitors to choose a time at least 24 hours after submission, but only the scheduling service can enforce this reliably. Do not change the live calendar until approved.
- Verify Web3Forms delivery, recipient inbox, permitted origins (including the custom domain), spam/rate limits, array-field handling, and redirect destination. Run a clearly labelled test enquiry only with approval. The Web3Forms browser access key is intended to be public; never place private credentials in source.
- Check all form fields and the privacy notice, retention practices and provider contracts, company disclosures, and actual UK GDPR obligations. The notice is an updated draft, not legal advice.
- Configure and validate branded email, SPF/DKIM/DMARC and booking notifications if the business selects a provider. No unverified mailbox is advertised.
- Review GitHub Pages commercial use restrictions and hosting suitability; assess security headers, HTTPS and DNS at the selected host. Do not change production DNS/hosting during review.
- Connect Search Console/Bing, submit the sitemap after deployment, evaluate actual mobile/desktop performance and privacy-preserving analytics. Add analytics only after a privacy review.
- Replace illustrative scenarios with genuine permissioned case studies when available. Do not fabricate client results, testimonials, or price claims.
- Review the social card and update campaign or service content as appropriate.
- Keep `main` as the production branch. Only merge after approval. Update the privacy notice and sitemap when relevant pages or form fields change.
