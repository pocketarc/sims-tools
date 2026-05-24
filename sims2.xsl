<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" indent="yes" doctype-system="about:legacy-compat" encoding="UTF-8"/>

  <!--
    Stylesheet for sims2.xml. Browsers run XSLT 1.0 client-side, so opening
    sims2.xml in Chrome/Firefox/Safari triggers this transform and renders
    interactive HTML. All presentation lives here: CSS, JS, layout, copy.
    Data stays clean in sims2.xml.

    Swap in Tailwind: replace the <style> block with a <link rel="stylesheet">
    pointing at a Tailwind CDN, and add utility classes to the elements below.
  -->

  <xsl:template match="/sims2">
    <html lang="en">
      <head>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title>The Sims 2 Items Database</title>
        <style>
          :root { color-scheme: light; }
          * { box-sizing: border-box; }
          body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
            line-height: 1.45;
            max-width: 1320px;
            margin: 0 auto;
            padding: 2rem 1.5rem 4rem;
            color: #1a1a1a;
            background: #fbfbf7;
          }
          h1 { font-size: 2.25rem; margin: 0 0 0.25rem; letter-spacing: -0.02em; }
          h2 {
            font-size: 1.6rem; margin: 3.5rem 0 0.5rem;
            padding-bottom: 0.4rem; border-bottom: 2px solid #2a2a2a;
            letter-spacing: -0.01em;
          }
          h2 small { color: #999; font-weight: 400; font-size: 0.95rem; }
          h3 { font-size: 1.1rem; margin: 2rem 0 0.4rem; color: #555; }
          h3 small { color: #aaa; font-weight: 400; }
          .summary { color: #666; font-size: 0.95rem; margin: 0.25rem 0 1rem; }
          .search { margin: 1rem 0 1.5rem; }
          .search input {
            width: 100%; padding: 0.7rem 1rem; font-size: 1rem;
            border: 1px solid #ccc; border-radius: 6px; background: #fff;
            font-family: inherit;
          }
          .search input:focus {
            outline: none; border-color: #c47a00;
            box-shadow: 0 0 0 3px rgba(196, 122, 0, 0.15);
          }
          .search-stats {
            font-size: 0.85rem; color: #888;
            margin: 0.4rem 0 0; min-height: 1.2em;
          }
          nav.toc {
            background: #fff; border: 1px solid #ddd; border-radius: 6px;
            padding: 1rem 1.25rem; margin: 1.5rem 0 2rem;
            columns: 3; column-gap: 1.5rem;
          }
          nav.toc a {
            display: block; text-decoration: none; color: #333;
            padding: 0.2rem 0; font-size: 0.9rem; break-inside: avoid;
          }
          nav.toc a:hover { color: #c47a00; text-decoration: underline; }
          nav.toc a .count { color: #aaa; }
          table.items {
            width: 100%; border-collapse: collapse;
            margin-bottom: 0.5rem; font-size: 0.92rem;
          }
          table.items thead th {
            background: #f0ede4; padding: 0.45rem 0.6rem; text-align: left;
            border-bottom: 2px solid #d0c8b0; font-size: 0.75rem;
            text-transform: uppercase; letter-spacing: 0.06em;
            color: #66614c; font-weight: 600;
          }
          table.items td {
            padding: 0.55rem 0.6rem; border-bottom: 1px solid #ebe6d8;
            vertical-align: top;
          }
          table.items tbody tr:hover { background: #fff8e7; }
          .item-name { font-weight: 600; color: #1a1a1a; }
          .item-desc {
            font-size: 0.85rem; color: #666; margin-top: 0.2rem;
            line-height: 1.4;
          }
          .cost {
            text-align: right; white-space: nowrap;
            font-variant-numeric: tabular-nums;
            color: #c47a00; font-weight: 600;
          }
          .mfr { color: #555; font-size: 0.85rem; }
          .motives, .skills { font-size: 0.83rem; color: #555; }
          .colours { text-align: center; color: #888; font-variant-numeric: tabular-nums; }
          .none { color: #ccc; }
          .motive-pos { color: #2e7d32; }
          .motive-neg { color: #c62828; }
          mark { background: #ffe9a8; padding: 0 1px; }
          .hidden { display: none !important; }
        </style>
        <script><xsl:text disable-output-escaping="yes"><![CDATA[
window.addEventListener('DOMContentLoaded', () => {
  const filter = document.getElementById('filter');
  const stats = document.getElementById('search-stats');
  if (!filter) return;

  // Cache references to all item rows, category tables (h3 + table), and pack sections.
  const rows = Array.from(document.querySelectorAll('tr.item-row'));
  const categories = Array.from(document.querySelectorAll('section .category-block'));
  const packs = Array.from(document.querySelectorAll('section.pack'));

  const apply = () => {
    const q = filter.value.toLowerCase().trim();

    let visibleCount = 0;
    for (const row of rows) {
      const text = row.dataset.search || '';
      const visible = !q || text.includes(q);
      row.classList.toggle('hidden', !visible);
      if (visible) visibleCount++;
    }

    for (const cat of categories) {
      const anyVisible = cat.querySelector('tr.item-row:not(.hidden)');
      cat.classList.toggle('hidden', !anyVisible);
    }
    for (const pack of packs) {
      const anyVisible = pack.querySelector('tr.item-row:not(.hidden)');
      pack.classList.toggle('hidden', !anyVisible);
    }

    if (stats) {
      stats.textContent = q
        ? visibleCount + ' of ' + rows.length + ' items match "' + q + '"'
        : '';
    }
  };

  filter.addEventListener('input', apply);
  // Allow ?q=... in the URL to pre-fill the search.
  const url = new URL(window.location.href);
  const initial = url.searchParams.get('q');
  if (initial) { filter.value = initial; apply(); }
});
]]></xsl:text></script>
      </head>
      <body>
        <h1>The Sims 2 Items Database</h1>
        <p class="summary">
          <xsl:value-of select="@total-items"/> buy-mode items across
          <xsl:value-of select="@pack-count"/> packs.
        </p>

        <div class="search">
          <input type="search" id="filter" placeholder="Filter by name, manufacturer, or description..." autocomplete="off"/>
          <p class="search-stats" id="search-stats"></p>
        </div>

        <nav class="toc">
          <xsl:for-each select="pack">
            <a>
              <xsl:attribute name="href">#pack-<xsl:value-of select="@id"/></xsl:attribute>
              <xsl:value-of select="@name"/>
              <span class="count"> (<xsl:value-of select="@item-count"/>)</span>
            </a>
          </xsl:for-each>
        </nav>

        <xsl:apply-templates select="pack"/>
      </body>
    </html>
  </xsl:template>

  <xsl:template match="pack">
    <section class="pack">
      <xsl:attribute name="id">pack-<xsl:value-of select="@id"/></xsl:attribute>
      <h2>
        <xsl:value-of select="@name"/>
        <small> &#8212; <xsl:call-template name="pack-type-label"/>, <xsl:value-of select="@release-year"/></small>
      </h2>
      <p class="summary"><xsl:value-of select="@item-count"/> items.</p>
      <xsl:apply-templates select="category"/>
    </section>
  </xsl:template>

  <xsl:template name="pack-type-label">
    <xsl:choose>
      <xsl:when test="@type = 'base'">base game</xsl:when>
      <xsl:when test="@type = 'expansion'">expansion</xsl:when>
      <xsl:when test="@type = 'stuff'">stuff pack</xsl:when>
      <xsl:otherwise><xsl:value-of select="@type"/></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <xsl:template match="category">
    <div class="category-block">
      <h3>
        <xsl:value-of select="@name"/>
        <small> (<xsl:value-of select="@item-count"/>)</small>
      </h3>
      <table class="items">
        <thead>
          <tr>
            <th>Item</th>
            <th>Cost</th>
            <th>Manufacturer</th>
            <th>Motives</th>
            <th>Skills</th>
            <th>&#9830;</th>
          </tr>
        </thead>
        <tbody>
          <xsl:apply-templates select="item"/>
        </tbody>
      </table>
    </div>
  </xsl:template>

  <xsl:template match="item">
    <tr class="item-row">
      <xsl:attribute name="data-search">
        <xsl:value-of select="translate(concat(name, ' ', manufacturer, ' ', description),
          'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')"/>
      </xsl:attribute>
      <td>
        <div class="item-name"><xsl:value-of select="name"/></div>
        <xsl:if test="description">
          <div class="item-desc"><xsl:value-of select="description"/></div>
        </xsl:if>
      </td>
      <td class="cost">
        <xsl:choose>
          <xsl:when test="cost">&#167;<xsl:value-of select="format-number(cost, '#,##0')"/></xsl:when>
          <xsl:otherwise><span class="none">&#8212;</span></xsl:otherwise>
        </xsl:choose>
      </td>
      <td class="mfr">
        <xsl:choose>
          <xsl:when test="manufacturer"><xsl:value-of select="manufacturer"/></xsl:when>
          <xsl:otherwise><span class="none">&#8212;</span></xsl:otherwise>
        </xsl:choose>
      </td>
      <td class="motives">
        <xsl:choose>
          <xsl:when test="motives/motive">
            <xsl:for-each select="motives/motive">
              <xsl:if test="position() &gt; 1"> &#183; </xsl:if>
              <span>
                <xsl:attribute name="class">
                  <xsl:choose>
                    <xsl:when test="starts-with(@delta, '-')">motive-neg</xsl:when>
                    <xsl:otherwise>motive-pos</xsl:otherwise>
                  </xsl:choose>
                </xsl:attribute>
                <xsl:value-of select="@name"/>
                <xsl:if test="@delta"><xsl:text> </xsl:text><xsl:value-of select="@delta"/></xsl:if>
              </span>
            </xsl:for-each>
          </xsl:when>
          <xsl:otherwise><span class="none">&#8212;</span></xsl:otherwise>
        </xsl:choose>
      </td>
      <td class="skills">
        <xsl:choose>
          <xsl:when test="skills"><xsl:value-of select="skills"/></xsl:when>
          <xsl:otherwise><span class="none">&#8212;</span></xsl:otherwise>
        </xsl:choose>
      </td>
      <td class="colours">
        <xsl:choose>
          <xsl:when test="colours"><xsl:value-of select="colours"/></xsl:when>
          <xsl:otherwise><span class="none">&#8212;</span></xsl:otherwise>
        </xsl:choose>
      </td>
    </tr>
  </xsl:template>
</xsl:stylesheet>
