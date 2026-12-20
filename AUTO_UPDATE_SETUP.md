# Soumi Ganguly | Portfolio

A responsive HTML portfolio for [soumiganguly.com](https://soumiganguly.com), built for the existing Soumi19/portfolio GitHub Pages project. The portrait, fonts, writing samples and interface assets are local. There are no API keys or npm dependencies.

## How the site updates

The existing GitHub Actions workflow runs when main changes, on a manual run and daily at 02:30 UTC (08:00 India time). This is the scheduled start. GitHub may queue the run. In Actions, open **HTML portfolio Pages and content sync** and select **Run workflow** to refresh early.

- The public repository list comes from GitHub for Soumi19. The project archive and homepage use creation date, so committing to an old project does not displace a new one. A complete, successful fetch replaces the stored repository list.
- Published writing comes from the Medium feed for @soumiganguly2021, Soumi’s ZNetwork author page, the public Muck Rack profile soumi-ganguly-1 when it can be read, and the HT Insight RSS feed for bylines matching both Soumi and Mahesh Ganguly. Listings link to original publications. Existing local readers and samples remain available.
- The site keeps previous publications when an old post drops off a feed. A source failure logs a warning and leaves the other sources running. Listings are deduplicated by publication address or Medium post ID. Different publishers may carry the same piece.
- A site without a readable public author feed, including some The Week or LinkedIn pages, may not appear automatically. The separate weekly discovery workflow submits possible matches for review. Search results never establish authorship.
- To add a confirmed article, append an object with title, url (HTTPS), source and date (YYYY-MM-DD) to publications-approved.json. The coauthor field is optional. Commit it to main. Do not add unverified name matches.
- New repository names and descriptions come from GitHub. The cover on a new project may be a general illustration. Add a matching WebP in images/projects named after the repository to customise it.

## Local use

Open index.html or use a local web server for the full PDF reader. From the extracted folder run `python3 -m http.server 8000` and open http://localhost:8000/. No database is required. The contact page prepares an email draft and visitors send it in their own email app. The portfolio assistant uses local answers.

## Editing and checks

- Static styling and behaviour live in site.css, site.js and guide.js.
- Edit scripts/build.py and scripts/design.py for layout and markup, and data/profile.json for professional details. Generated HTML is rebuilt on deployment.
- Read-only portfolio details are in data/portfolio.json, data/articles.json, data/article-documents.json and data/reviews.json. The changing listings are data/repositories.json and data/discovered.json.
- Python 3.11+ is recommended. Run `python3 scripts/test_feeds.py` for the offline checks, `python3 scripts/feeds.py` to refresh, then `python3 scripts/build.py` and `python3 scripts/check.py` to generate and check a clean dist folder. On GitHub the two Node entry points run Python with the existing Pages build process.
- Keep the CNAME and .github/workflows directory. Use GitHub Actions as the Pages source. Keep all 23 PDFs and the bundled PDF.js licence. Files served by a public site can be saved by visitors.
- To revert a release, revert its commit through GitHub or Git and let the normal Pages job complete. Never force-push a rollback.

