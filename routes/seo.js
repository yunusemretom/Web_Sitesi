const express = require('express');
const router = express.Router();
const { getProjects, getBlogPosts } = require('../services/content');
const { routeFor } = require('../config/i18n');

const SITE_URL = 'https://www.yunusemretom.me';
const PAGES = ['home', 'about', 'projects', 'competitions', 'blog', 'contact'];

const xmlEscape = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function urlEntry(paths, lastmod) {
  // paths: { tr, en } — each URL lists both language versions as alternates
  return ['tr', 'en'].map(l => [
    '  <url>',
    `    <loc>${xmlEscape(SITE_URL + paths[l])}</loc>`,
    lastmod ? `    <lastmod>${xmlEscape(lastmod)}</lastmod>` : null,
    `    <xhtml:link rel="alternate" hreflang="tr" href="${xmlEscape(SITE_URL + paths.tr)}"/>`,
    `    <xhtml:link rel="alternate" hreflang="en" href="${xmlEscape(SITE_URL + paths.en)}"/>`,
    `    <xhtml:link rel="alternate" hreflang="x-default" href="${xmlEscape(SITE_URL + paths.tr)}"/>`,
    '  </url>'
  ].filter(Boolean).join('\n')).join('\n');
}

router.get('/sitemap.xml', async (req, res, next) => {
  try {
    const [projects, posts] = await Promise.all([getProjects('tr', false), getBlogPosts('tr')]);
    const entries = [
      ...PAGES.map(p => urlEntry({ tr: routeFor(p, 'tr'), en: routeFor(p, 'en') })),
      ...projects.map(p => urlEntry({ tr: routeFor('projects', 'tr') + '/' + p.slug, en: routeFor('projects', 'en') + '/' + p.slug })),
      ...posts.map(p => urlEntry({ tr: routeFor('blog', 'tr') + '/' + p.slug, en: routeFor('blog', 'en') + '/' + p.slug }, p.publishedAt))
    ];
    res.type('application/xml').set('Cache-Control', 'public, max-age=3600').send(
      '<?xml version="1.0" encoding="UTF-8"?>\n' +
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
      entries.join('\n') + '\n</urlset>\n'
    );
  } catch (error) { next(error); }
});

router.get('/robots.txt', (req, res) => {
  res.type('text/plain').send(`User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`);
});

// Old single-language URLs from the first version of the site: keep them working.
router.get('/about', (req, res) => res.redirect(301, routeFor('about', 'tr')));
router.get('/projects', (req, res) => res.redirect(301, routeFor('projects', 'tr')));
router.get('/contact', (req, res) => res.redirect(301, routeFor('contact', 'tr')));

module.exports = router;
