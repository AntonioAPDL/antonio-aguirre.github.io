'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');
const { makeDemoData, SCENARIOS } = require('./fixtures/demo_plot_data.cjs');
const root = path.resolve(__dirname, '..');
const colors = { text: '#222', grid: '#ddd', line: '#168', surface: '#fff' };

function loadScript(filename, names) {
  const calls = [];
  const source = fs.readFileSync(path.join(root, 'public/js', filename), 'utf8');
  const context = {
    window: {}, Date, console,
    document: { readyState: 'loading', addEventListener() {}, documentElement: {} },
    getComputedStyle: () => ({ getPropertyValue: () => '' }),
    Plotly: { react: (...args) => calls.push(args), purge: () => calls.push(['purged']) }
  };
  context.window.Plotly = context.Plotly;
  // Expose private functions only in the test VM; production scripts stay encapsulated.
  vm.runInNewContext(source.replace(/\}\)\(\);\s*$/, `globalThis.api = {${names.join(',')}};})();`), context);
  return { api: context.api, calls };
}

function renderFlow(scale, scenario, overrides = {}) {
  const { api, calls } = loadScript('sanlorenzo_flow.js', ['UsgsIvPlot', 'extractSeries']);
  const data = makeDemoData(scenario);
  const plot = {
    config: { mode: 'discharge', yLabel: 'Discharge', dailyAvgMinCoverage: 0.9, ...overrides },
    currentScale: scale,
    chartEl: {},
    resolveTimelineWindow: () => [new Date(data.init - 20 * 86400000), new Date(+data.init + 10 * 86400000)],
    updateAriaLabel() {}, setLoadedState() {}, setStatus() {}
  };
  api.UsgsIvPlot.prototype.renderPlot.call(plot, {
    points: api.extractSeries(data.usgs.value.timeSeries[0].values[0].value.map(row => ({
      properties: {
        monitoring_location_id: 'USGS-11160500', parameter_code: '00060',
        time_series_id: 'test-series', unit_of_measure: 'ft^3/s',
        time: row.dateTime, value: row.value
      }
    })), { siteId: '11160500', parameterCd: '00060' }).points,
    siteName: 'Big Trees', units: 'cfs', lastObs: data.init, lastRefresh: data.init,
    forecastPayload: data.flow
  });
  return calls[0];
}

function assertAutomatic(axis) {
  assert.equal(axis.autorange, true);
  assert.equal(axis.range, undefined);
  assert.equal(axis.autorangeoptions?.clipmin, undefined);
  assert.equal(axis.autorangeoptions?.minallowed, undefined);
  assert.equal(axis.autorangeoptions?.clipmax, undefined);
  assert.equal(axis.autorangeoptions?.maxallowed, undefined);
}

function assertLayoutLabels(layout) {
  assert.equal(layout.legend.yanchor, 'bottom');
  for (const annotation of layout.annotations || []) {
    const floodReference = annotation.name?.startsWith('flood-');
    assert.equal(annotation.xanchor, floodReference ? 'left' : 'right');
    assert.equal(annotation.yanchor, floodReference && annotation.name !== 'flood-minor' ? 'bottom' : 'top');
    assert.equal(annotation.font.color, layout.font.color);
    assert.equal(annotation.bgcolor, layout.hoverlabel.bgcolor);
  }
}

const floodReferences = { floodMinorCfs: 7402.38, floodMajorCfs: 14895.73 };

for (const scale of ['log1p', 'linear']) {
  test(`flood references ${scale}: preserve the paper's discharge values and the theme`, () => {
    const [, , layout] = renderFlow(scale, 'quiet', floodReferences);
    const references = layout.shapes.filter((shape) => shape.name?.startsWith('flood-'));
    assert.equal(references.length, 2);
    references.forEach((shape, i) => {
      const raw = i === 0 ? floodReferences.floodMinorCfs : floodReferences.floodMajorCfs;
      assert.equal(shape.y0, scale === 'log1p' ? Math.log1p(raw) : raw);
      assert.equal(shape.y0, shape.y1);
      assert.equal(shape.xref, 'paper');
      assert.equal(shape.yref, 'y');
      assert.equal(shape.line.dash, 'dash');
      assert.equal(shape.line.color, layout.font.color);
    });
    assert.match(layout.annotations[0].text, /Minor ref\.: 7,402 cfs/);
    assert.match(layout.annotations[1].text, /Major ref\.: 14,896 cfs/);
    assertAutomatic(layout.yaxis);
    assert.equal(layout.yaxis.rangemode, 'tozero');
    assertLayoutLabels(layout);
    assert.ok(layout.shapes.every((shape) => shape.type === 'line'), 'no flood-classification bands');
  });
}

test('explicit cfs references convert to the observed units before transforming', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['buildThresholdShapes']);
  for (const scale of ['log1p', 'linear']) {
    const result = api.buildThresholdShapes({ mode: 'discharge', ...floodReferences }, colors, scale, 'cms');
    result.shapes.forEach((shape, i) => {
      const raw = (i === 0 ? 7402.38 : 14895.73) * 0.0283168466;
      assert.equal(shape.y0, scale === 'log1p' ? Math.log1p(raw) : raw);
    });
    assert.match(result.annotations[0].text, /210 cms/);
    assert.match(result.annotations[1].text, /422 cms/);
  }
  assert.equal(api.buildThresholdShapes({ mode: 'discharge', ...floodReferences }, colors, 'linear', 'unknown').shapes.length, 0);
});

test('stage references remain in feet and optional moderate references retain ordering', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['buildThresholdShapes']);
  const result = api.buildThresholdShapes({
    mode: 'stage', thresholdMinor: 16.5, thresholdModerate: 19.5, thresholdMajor: 21.76, ...floodReferences
  }, colors, 'log1p', 'ft');
  assert.deepEqual(Array.from(result.shapes, (shape) => shape.y0), [16.5, 19.5, 21.76]);
  assert.match(result.annotations[0].text, /Minor flood: 16\.5 ft/);
  assert.match(result.annotations[2].text, /Major flood: 21\.76 ft/);
});

test('missing or invalid reference pairs do not draw misleading flood lines', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['buildThresholdShapes']);
  for (const overrides of [
    {}, { thresholdMinor: 10 }, { thresholdMinor: -1, thresholdMajor: 20 },
    { thresholdMinor: 20, thresholdMajor: 10 },
    { thresholdMinor: 10, thresholdModerate: 30, thresholdMajor: 20 }
  ]) {
    const result = api.buildThresholdShapes({ mode: 'discharge', ...overrides }, colors, 'linear', 'cfs');
    assert.equal(result.shapes.length, 0);
    assert.equal(result.annotations.length, 0);
  }
});

test('configuration distinguishes explicit cfs from native-unit references', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['UsgsIvPlot']);
  const config = api.UsgsIvPlot.prototype.readConfig({ dataset: {
    mode: 'discharge', floodMinorCfs: '7402.38', floodMajorCfs: '14895.73', thresholdMinor: '210'
  } });
  assert.equal(config.floodMinorCfs, 7402.38);
  assert.equal(config.floodMajorCfs, 14895.73);
  assert.equal(config.thresholdMinor, 210);
  assert.equal(config.thresholdMajor, null);
});

for (const scale of ['log1p', 'linear']) {
  for (const scenario of SCENARIOS) {
    test(`flow ${scale}: ${scenario} retains automatic range and all interval bounds`, () => {
      const [, traces, layout] = renderFlow(scale, scenario);
      assertAutomatic(layout.yaxis);
      assertLayoutLabels(layout);
      assert.equal(layout.yaxis.rangemode, 'tozero');
      assert.ok(traces.some((trace) => trace.fill === 'tonexty'));
      for (const trace of traces) {
        assert.equal(trace.y.length, trace.customdata.length);
        trace.y.forEach((value, i) => {
          assert.ok(Number.isFinite(value));
          const expected = scale === 'log1p' ? Math.log1p(trace.customdata[i]) : trace.customdata[i];
          assert.equal(value, expected);
        });
      }
      const peak = Math.max(...traces.flatMap((trace) => trace.y));
      if (scenario === 'extreme' || scenario === 'observed-peak' || scenario === 'missing') {
        assert.ok(peak > (scale === 'linear' ? 30 : 10));
      }
    });
  }
}

test('optional transformed 2-10 bounds extend autorange rather than clipping values', () => {
  const [, , layout] = renderFlow('log1p', 'extreme', { yMinLog1p: 2, yMaxLog1p: 10 });
  assertAutomatic(layout.yaxis);
  assert.deepEqual(Array.from(layout.yaxis.autorangeoptions.include), [2, 10]);
});

test('shared raw-unit bounds are transformed only for the log view', () => {
  for (const scale of ['log1p', 'linear']) {
    const [, , layout] = renderFlow(scale, 'extreme', { yMin: 0, yMax: 30 });
    assertAutomatic(layout.yaxis);
    assert.deepEqual(Array.from(layout.yaxis.autorangeoptions.include), [0, scale === 'log1p' ? Math.log1p(30) : 30]);
  }
});

for (const scenario of SCENARIOS) {
  test(`climate ${scenario}: observed and forecast bands share an uncapped automatic axis`, () => {
    const { api, calls } = loadScript('gefs_forecast_panel.js', ['renderPrecipChart', 'renderSoilChart']);
    const { init, gefs } = makeDemoData(scenario);
    api.renderPrecipChart({}, gefs, init, 20, colors, []);
    api.renderSoilChart({}, gefs, init, 20, colors, []);
    assert.equal(calls.length, 2);
    for (const [, traces, layout] of calls) {
      assertAutomatic(layout.yaxis);
      assertLayoutLabels(layout);
      assert.ok(traces.some((trace) => trace.fill === 'toself'));
      assert.equal(layout.yaxis.tickformat, '.4~g');
      assert.ok(traces.flatMap((trace) => trace.y).every(Number.isFinite));
    }
    assert.equal(calls[0][2].yaxis.rangemode, 'tozero');
    assert.equal(calls[1][2].yaxis.rangemode, 'tozero');
    if (scenario === 'extreme') {
      assert.equal(Math.max(...calls[0][1].flatMap((trace) => trace.y)), 500);
      assert.ok(Math.max(...calls[1][1].flatMap((trace) => trace.y)) > 0.9);
      assert.equal(Math.min(...calls[1][1].flatMap((trace) => trace.y)), 0.01);
    }
  });
}

test('no usable climate data purges the old plot and produces warnings', () => {
  const { api, calls } = loadScript('gefs_forecast_panel.js', ['renderPrecipChart', 'renderSoilChart']);
  const warnings = [];
  api.renderPrecipChart({}, {}, new Date(), 20, colors, warnings);
  api.renderSoilChart({}, {}, new Date(), 20, colors, warnings);
  assert.equal(calls.length, 2);
  assert.ok(calls.every((call) => call[0] === 'purged'));
  assert.equal(warnings.length, 2);
});

test('production page has no hard or reference range and keeps log1p as default', () => {
  const html = fs.readFileSync(path.join(root, 'demos.html'), 'utf8');
  assert.doesNotMatch(html, /data-y-(?:min|max)[\w-]*=/);
  assert.match(html, /data-discharge-scale="log1p"/);
  assert.match(html, /data-flood-minor-cfs="7402\.38"/);
  assert.match(html, /data-flood-major-cfs="14895\.73"/);
  assert.match(html, /USGS rating 40\.0/);
});


const observationConfig = { siteId: '11160500', parameterCd: '00060', period: 'P20D' };
const observation = (time, value, overrides = {}) => ({ properties: {
  monitoring_location_id: 'USGS-11160500', parameter_code: '00060',
  time_series_id: 'test-series', unit_of_measure: 'ft^3/s', time, value, ...overrides
} });

test('modern USGS observations sort, deduplicate and skip null/unrelated data', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['extractSeries']);
  const a = observation('2026-12-20T00:00:00Z', '10');
  const b = observation('2026-12-21T00:00:00+00:00', '15');
  const out = api.extractSeries([b, a, b, observation('2026-12-22T00:00:00Z', null),
    observation('2026-12-23T00:00:00Z', '99', { monitoring_location_id: 'USGS-other' })], observationConfig);
  assert.equal(out.units, 'cfs');
  assert.deepEqual(Array.from(out.points, p => p.y), [10, 15]);
  assert.deepEqual(Array.from(out.points, p => p.x.toISOString()),
    ['2026-12-20T00:00:00.000Z', '2026-12-21T00:00:00.000Z']);
});

test('modern USGS parser rejects conflicting timestamps, mixed series and wrong units', () => {
  const { api } = loadScript('sanlorenzo_flow.js', ['extractSeries']);
  const a = observation('2026-12-20T00:00:00Z', '10');
  for (const b of [observation('2026-12-20T00:00:00Z', '11'),
    observation('2026-12-21T00:00:00Z', '15', { time_series_id: 'other' }),
    observation('2026-12-21T00:00:00Z', '15', { unit_of_measure: 'm^3/s' })]) {
    assert.throws(() => api.extractSeries([a, b], observationConfig));
  }
});
