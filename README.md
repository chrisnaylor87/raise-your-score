# Raise Your Score

Static site with Decap CMS. Build with Python 3.12: `pip install -r requirements.txt` then `python build.py`. Output: `_site`. Netlify uses the included configuration. The original homepage, interactive scripts and editorial policy are retained; article content is in `articles/` and layouts in `templates/`.

Create a separate Netlify test project from this repository before linking the live project. Configure GitHub OAuth for Decap CMS using Netlify's external OAuth provider settings (GitHub OAuth callback `https://api.netlify.com/auth/done`); never commit secrets. See https://decapcms.org/docs/github-backend/. Visit `/admin/` on the test deployment and test sign-in, draft, publish and rebuild. The CMS is not authenticated until this setup is complete. The repository is public, so draft branches may be publicly visible. Use a private repository if drafts must be confidential.

Keep article slugs stable. The newest flagged article is featured; if none is flagged the newest article is featured. The homepage shows three additional articles; the Hub shows all; each article recommends up to three others. SEO metadata and sitemap are generated automatically. Dates are editorial dates, not build dates.
