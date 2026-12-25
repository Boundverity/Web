# Boundverity website

The website for Boundverity Technologies Ltd: https://boundverity.com

Plain HTML, CSS and JavaScript with no build step, hosted on GitHub Pages.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | Homepage, including the enquiry form |
| `privacy.html` | Privacy notice |
| `terms.html` | Website terms |
| `404.html` | Shown when a page can't be found |
| `social-card.png` | Preview image for shared links (1200 × 630) |
| `sitemap.xml`, `robots.txt` | For search engines |
| `CNAME` | Custom domain for GitHub Pages |

## Preview locally

```sh
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Making changes

- Work on a branch and check it on desktop and mobile before merging to `main`.
- Each page has its own copy of the styles, header and footer, so make shared changes in every page.
- **If the enquiry form changes, update "What we collect" in `privacy.html` and its "Last updated" date.**
- If you change a service, check that the homepage and the form options still match.
- When a page changes, update its date in `sitemap.xml`.

## Services used

- **Web3Forms** emails form submissions to us. Its access key in `index.html` is meant to be public.
- **Cal.com** handles bookings. Visitors go there after sending the form.
- **Google Fonts** supplies Inter and Newsreader.
