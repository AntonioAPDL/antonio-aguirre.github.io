'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { makeDemoData, SCENARIOS } = require('../fixtures/demo_plot_data.cjs');

const baseUrl = process.env.DEMO_BASE_URL || 'http://127.0.0.1:4012';
const output = process.env.DEMO_QA_DIR || fs.mkdtempSync(path.join(os.tmpdir(), 'demo-axis-qa-'));
const selectors = ['.usgs-iv-plot__chart', '.gefs-forecast-precip', '.gefs-forecast-soil'];
const results = [];
fs.mkdirSync(output, { recursive: true });

async function checkBounds(page, label) {
  const plots = await page.evaluate((selectors) => selectors.map((selector) => {
    const plot = document.querySelector(selector);
    const axis = plot._fullLayout.yaxis;
    const values = plot.data
      .filter((trace) => trace.visible !== false && trace.visible !== 'legendonly')
      .flatMap((trace) => Array.from(trace.y || []).filter(Number.isFinite));
    const rect = plot.getBoundingClientRect();
    const legend = plot.querySelector('.legend')?.getBoundingClientRect();
    const references = (plot._fullLayout.shapes || [])
      .filter((shape) => shape.name?.startsWith('flood-'));
    const labels = Array.from(plot.querySelectorAll('.annotation-text'))
      .map((node) => node.getBoundingClientRect());
    return {
      selector, range: axis.range, autorange: axis.autorange,
      min: Math.min(...values), max: Math.max(...values),
      ticks: Array.from(plot.querySelectorAll('.ytick text')).map((node) => node.textContent),
      legendBottom: legend?.bottom,
      plotTop: rect.top + plot._fullLayout._size.t,
      references: references.map((shape) => ({ name: shape.name, y: shape.y0, color: shape.line.color })),
      logScale: axis.title.text.includes('log(x + 1)'),
      textColor: plot._fullLayout.font.color,
      labels: labels.map((rect) => ({ left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom })),
      labelsOverlap: labels.some((a, i) => labels.slice(i + 1).some((b) =>
        a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom)),
      labelsWithinChart: Array.from(plot.querySelectorAll('.annotation-text')).every((node) => {
        const label = node.getBoundingClientRect();
        return label.left >= rect.left && label.right <= rect.right &&
          label.top >= rect.top && label.bottom <= rect.bottom;
      })
    };
  }), selectors);
  for (const plot of plots) {
    if (plot.labelsOverlap || plot.legendBottom > plot.plotTop) {
      await page.locator(plot.selector).screenshot({ path: path.join(output, `${label}-layout-failure.png`) });
      console.error(JSON.stringify(plot));
    }
    assert.equal(plot.autorange, true, `${label}: ${plot.selector} must remain automatic`);
    assert.ok(Number.isFinite(plot.min) && Number.isFinite(plot.max), `${label}: missing values`);
    assert.ok(plot.range[1] > plot.range[0], `${label}: degenerate range`);
    assert.equal(plot.range[0], 0, `${label}: ${plot.selector} must include physical zero`);
    assert.ok(plot.range[0] <= plot.min + 1e-10, `${label}: lower values clipped ${JSON.stringify(plot)}`);
    assert.ok(plot.range[1] >= plot.max - 1e-10, `${label}: upper values clipped ${JSON.stringify(plot)}`);
    assert.ok(plot.range[1] > plot.max, `${label}: missing headroom`);
    assert.equal(new Set(plot.ticks).size, plot.ticks.length, `${label}: duplicate tick labels`);
    assert.ok(plot.legendBottom <= plot.plotTop, `${label}: legend overlaps the plotting area`);
    assert.ok(plot.labelsWithinChart, `${label}: annotation clipped by chart edge`);
    assert.equal(plot.labelsOverlap, false, `${label}: chart annotations overlap`);
    if (plot.selector === selectors[0]) {
      assert.equal(plot.references.length, 2, `${label}: missing flood references`);
      plot.references.forEach((reference, i) => {
        const cfs = i === 0 ? 7402.38 : 14895.73;
        assert.equal(reference.name, i === 0 ? 'flood-minor' : 'flood-major');
        assert.equal(reference.y, plot.logScale ? Math.log1p(cfs) : cfs);
        assert.ok(reference.y > plot.range[0] && reference.y < plot.range[1], `${label}: reference clipped`);
        assert.equal(reference.color, plot.textColor, `${label}: reference did not follow theme`);
      });
    }
  }
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false,
    `${label}: page-wide overflow`);
  results.push({ label, plots });
  return plots;
}

async function main() {
  const browser = await chromium.launch({
    ...(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {}),
    headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage']
  });
  try {
    for (const scenario of SCENARIOS) {
      for (const width of [1440, 390]) {
        for (const theme of ['light', 'dark']) {
          const context = await browser.newContext({ viewport: { width, height: width === 390 ? 667 : 1000 } });
          const page = await context.newPage();
          const errors = [];
          page.on('pageerror', (error) => errors.push(error.message));
          const data = makeDemoData(scenario);
          await page.addInitScript((theme) => localStorage.setItem('theme', theme), theme);
          const features = data.usgs.value.timeSeries[0].values[0].value.map((row) => ({
            type: 'Feature', properties: {
              monitoring_location_id: 'USGS-11160500', parameter_code: '00060',
              time_series_id: 'test-series', unit_of_measure: 'ft3/s',
              time: row.dateTime, value: row.value
            }
          }));
          const midpoint = Math.floor(features.length / 2);
          let observationPages = 0;
          await page.route('https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?**', (route) => {
            const url = new URL(route.request().url());
            observationPages++;
            assert.equal(url.searchParams.get('monitoring_location_id'), 'USGS-11160500');
            assert.equal(url.searchParams.get('parameter_code'), '00060');
            assert.ok(url.searchParams.get('datetime').includes('/'));
            const second = url.searchParams.has('offset');
            url.searchParams.set('offset', String(midpoint));
            return route.fulfill({ json: {
              type: 'FeatureCollection',
              features: second ? [...features.slice(midpoint), features[0]] :
                [...features.slice(0, midpoint), { ...features[0], properties: {
                  ...features[0].properties, value: null
                } }],
              links: second ? [] : [{ rel: 'next', href: url.href }]
            } });
          });
          await page.route('**/big_trees_latest.json*', (route) => route.fulfill({ json: data.flow }));
          await page.route('**/gefs_big_trees_latest.json*', (route) => route.fulfill({ json: data.gefs }));
          await page.route('**/climate_daily_ppt_soil.csv*', (route) => route.fulfill({
            contentType: 'text/csv',
            body: 'timestamp,daily_avg_ppt,daily_avg_soil_ERA5,daily_avg_soil_NWM_SOIL_M,daily_avg_soil_NWM_SOIL_W\n'
          }));
          // Keep CSS and application scripts from the build under test, not production.
          await page.route('https://antonio-de-leon.com/public/**', async (route) => {
            const url = new URL(route.request().url());
            const response = await page.request.get(`${baseUrl}${url.pathname}`);
            return route.fulfill({ response });
          });
          await page.goto(`${baseUrl}/demos/`, { waitUntil: 'networkidle' });
          assert.equal(observationPages, 2, 'Both observation pages must be requested');
          await page.waitForFunction((selectors) => selectors.every((selector) => {
            const plot = document.querySelector(selector);
            return plot && plot._fullLayout && plot.data?.length;
          }), selectors);
          const label = `${scenario}-${width}-${theme}`;
          const initial = await checkBounds(page, `${label}-log1p`);
          assert.equal(await page.locator('[data-plot-scale="log1p"]').getAttribute('aria-pressed'), 'true');
          assert.equal(initial[0].range[0], 0);
          if (scenario === 'elevated' || scenario === 'steady-positive') {
            assert.ok(initial.every((plot) => plot.min > 0), 'positive-only fixtures must exercise a nonzero data minimum');
          }

          await page.locator('[data-plot-scale="linear"]').click();
          await page.waitForFunction(() => !document.querySelector('.usgs-iv-plot__chart')._fullLayout.yaxis.title.text.includes('log(x + 1)'));
          const linear = await checkBounds(page, `${label}-linear`);
          assert.equal(linear[0].range[0], 0);
          assert.equal(linear[1].range[0], 0);

          // Hiding a complete forecast group must refit; restoring it must restore the upper band.
          await page.evaluate(async () => {
            const plot = document.querySelector('.usgs-iv-plot__chart');
            const indices = plot.data.flatMap((trace, index) => trace.legendgroup === 'NWS medium' ? [index] : []);
            await Plotly.restyle(plot, { visible: 'legendonly' }, indices);
          });
          await checkBounds(page, `${label}-hidden-forecast`);
          if (scenario === 'extreme') {
            const max = await page.evaluate(() => document.querySelector('.usgs-iv-plot__chart')._fullLayout.yaxis.range[1]);
            assert.ok(max < linear[0].range[1], 'hiding a high band must reduce the range');
          }
          await page.evaluate(async () => {
            const plot = document.querySelector('.usgs-iv-plot__chart');
            await Plotly.restyle(plot, { visible: true });
          });
          await checkBounds(page, `${label}-restored-forecast`);
          await page.locator('[data-plot-scale="log1p"]').click();
          await page.waitForFunction(() => document.querySelector('.usgs-iv-plot__chart')._fullLayout.yaxis.title.text.includes('log(x + 1)'));

          // Reapplying automatic ranges must recover from an intentionally cropped manual zoom.
          await page.evaluate(async (selectors) => {
            for (const selector of selectors) {
              const plot = document.querySelector(selector);
              await Plotly.relayout(plot, { 'yaxis.range': [0.1, 0.2] });
              await Plotly.relayout(plot, { 'yaxis.autorange': true });
            }
          }, selectors);
          await checkBounds(page, `${label}-reset`);
          if (scenario === 'quiet') {
            await page.evaluate(() => document.querySelector('[data-theme-toggle]').click());
            await page.waitForFunction((selectors) => selectors.every((selector) => {
              const plot = document.querySelector(selector);
              const text = getComputedStyle(document.documentElement).getPropertyValue('--text-color').trim();
              const marker = plot._fullLayout.shapes.find((shape) => shape.xref === 'x' && shape.yref === 'paper');
              return plot._fullLayout.font.color === text && marker?.line.color === text;
            }), selectors);
            await checkBounds(page, `${label}-theme-switch`);
            await page.evaluate(() => document.querySelector('[data-theme-toggle]').click());
            await page.waitForFunction((selectors) => selectors.every((selector) => {
              const plot = document.querySelector(selector);
              return plot._fullLayout.font.color === getComputedStyle(document.documentElement).getPropertyValue('--text-color').trim();
            }), selectors);
          }
          if (scenario === 'extreme' || scenario === 'quiet' || scenario === 'elevated') {
            for (const selector of selectors) {
              await page.locator(selector).screenshot({
                path: path.join(output, `${label}-${selector.slice(1)}.png`)
              });
            }
          }
          assert.deepEqual(errors, [], `${label}: browser exceptions`);
          await context.close();
        }
      }
    }

    // A cold observation outage must not claim a live observation refresh.
    const failedContext = await browser.newContext();
    const failedPage = await failedContext.newPage();
    await failedPage.route('https://api.waterdata.usgs.gov/**', (route) =>
      route.fulfill({ status: 503, json: {} }));
    await failedPage.route('https://antonio-de-leon.com/public/**', async (route) => {
      const url = new URL(route.request().url());
      return route.fulfill({ response: await failedPage.request.get(`${baseUrl}${url.pathname}`) });
    });
    await failedPage.goto(`${baseUrl}/demos/`, { waitUntil: 'domcontentloaded' });
    await failedPage.waitForFunction(() =>
      document.querySelector('.usgs-iv-plot .plot-status').textContent.includes('NOAA Big Trees guidance'));
    assert.ok(await failedPage.getByRole('link', { name: 'NOAA Big Trees guidance' }).isVisible());
    assert.equal(await failedPage.locator('.usgs-iv-plot .plot-status').textContent()
      .then((status) => status.includes('Updated:')), false);
    await failedContext.close();

    // Confirm the reference-window escape hatch on the actual pinned Plotly release.
    const page = await browser.newPage();
    await page.goto(`${baseUrl}/demos/`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => !!window.Plotly);
    const ranges = await page.evaluate(async () => {
      const plot = document.createElement('div');
      document.body.appendChild(plot);
      const axis = { autorange: true, rangemode: 'tozero', autorangeoptions: { include: [2, 10] } };
      await Plotly.newPlot(plot, [{ y: [3, 4, 5] }], { yaxis: axis });
      const reference = plot._fullLayout.yaxis.range.slice();
      await Plotly.react(plot, [{ y: [0, 5, 12] }], { yaxis: axis });
      return [reference, plot._fullLayout.yaxis.range.slice()];
    });
    assert.ok(ranges[0][0] <= 2 && ranges[0][1] >= 10);
    assert.equal(ranges[0][0], 0);
    assert.ok(ranges[1][0] <= 0 && ranges[1][1] > 12);
    await page.close();
    fs.writeFileSync(path.join(output, 'results.json'), JSON.stringify(results, null, 2));
    console.log(`PASS: ${results.length} browser checks; ${SCENARIOS.length} scenarios, both scales, 2 widths, 2 themes. Evidence: ${output}`);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
