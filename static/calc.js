/* Septic Owner Guide calculators. Each widget is a <form class="calc" data-calc="..."> and updates live. */
(function () {
  var $ = function (f, n) { return f.querySelector('[name="' + n + '"]'); };
  var val = function (f, n) { var e = $(f, n); return e ? (e.type === 'checkbox' ? e.checked : e.value) : null; };
  var num = function (f, n) { return parseFloat(val(f, n)) || 0; };
  var usd = function (x) { return '$' + (Math.round(x / 10) * 10).toLocaleString('en-US'); };
  var gal = function (x) { return Math.round(x).toLocaleString('en-US') + ' gallons'; };
  var galA = function (x) { return Math.round(x).toLocaleString('en-US') + '-gallon'; };
  var out = function (f, html) { f.querySelector('.calc-out').innerHTML = html; };

  /* ---------- Installation cost ---------- */
  // Installed price ranges for a 3-bedroom home (Angi/HomeAdvisor national data; see page sources).
  var SYSTEMS = {
    conventional: { lo: 3600, hi: 12400, name: 'Conventional gravity (anaerobic) system' },
    chamber: { lo: 5000, hi: 12000, name: 'Chamber system' },
    drip: { lo: 8000, hi: 18000, name: 'Drip distribution system' },
    sand: { lo: 7000, hi: 18000, name: 'Sand filter system' },
    aerobic: { lo: 10000, hi: 20000, name: 'Aerobic treatment unit (ATU)' },
    mound: { lo: 10000, hi: 20000, name: 'Mound system' }
  };
  var BED = { 1: 0.85, 2: 0.85, 3: 1, 4: 1.15, 5: 1.3, 6: 1.45 };
  var SITE = { easy: 0.9, average: 1, hard: 1.25 };
  var REGION = { south: 0.85, midwest: 1, west: 1.1, northeast: 1.2, high: 1.3 };
  function install(f) {
    var s = SYSTEMS[val(f, 'system')], b = BED[val(f, 'beds')], k = b * SITE[val(f, 'site')] * REGION[val(f, 'region')];
    var lo = s.lo * k, hi = s.hi * k, perc = val(f, 'perc'), plo = 0, phi = 0;
    if (perc) { plo = 750; phi = 1900; }
    var mid = Math.sqrt(lo * hi);
    out(f, '<p>Estimated total for ' + (/^[aeiou]/i.test(s.name) ? 'an ' : 'a ') + s.name.charAt(0).toLowerCase() + s.name.slice(1) + ':</p>' +
      '<p class="calc-big">' + usd(lo + plo) + ' – ' + usd(hi + phi) + '</p>' +
      '<p>A typical quote for this setup lands around <strong>' + usd(mid + (plo + phi) / 2) + '</strong>.</p>' +
      '<ul><li>System, tank and drain field installed: ' + usd(lo) + ' – ' + usd(hi) + '</li>' +
      (perc ? '<li>Perc / soil test: $750 – $1,900</li>' : '') +
      '<li>Minimum tank size to plan for: ' + gal(tankFor(val(f, 'beds'))) + ' (typical rule; your state may differ)</li></ul>' +
      '<p class="calc-note">Planning estimate built from published national ranges, adjusted for home size, site difficulty and regional labor costs. Permit fees, tree removal and electrical work for pumps or aerators are extra in many counties. Get at least three written quotes.</p>');
  }
  function tankFor(beds) { beds = parseInt(beds, 10); return beds <= 3 ? 1000 : 1000 + 250 * (beds - 3); }

  /* ---------- Tank size by bedrooms and state ---------- */
  var RULES = {
    typical: { name: 'Typical rule used by many codes', f: function (b) { return b <= 3 ? 1000 : 1000 + 250 * (b - 3); }, disp: 0.2 },
    AZ: { name: 'Arizona (fixture count within the bedroom limit)', f: function (b) { return b <= 3 ? 1000 : b === 4 ? 1250 : null; } },
    CA: { name: 'California Plumbing Code (local agencies may differ)', f: function (b) { return b <= 2 ? 750 : b === 3 ? 1000 : b === 4 ? 1200 : b <= 6 ? 1500 : null; } },
    CO: { name: 'Colorado', f: function (b) { return b <= 3 ? 1000 : 1250 + 250 * (b - 4); } },
    FL: { name: 'Florida (typical floor area for the bedroom count)', f: function (b) { return b <= 3 ? 900 : b === 4 ? 1050 : b === 5 ? 1200 : null; } },
    GA: { name: 'Georgia', f: function (b) { return b <= 4 ? 1000 : 1000 + 250 * (b - 4); } },
    IL: { name: 'Illinois', f: function (b) { return b <= 2 ? 750 : b <= 7 ? [1000, 1250, 1500, 1750, 2000][b - 3] : null; }, dispTable: { 1: 1125, 2: 1125, 3: 1500, 4: 2000, 5: 2200, 6: 2600, 7: 3000 } },
    MD: { name: 'Maryland', f: function (b) { return b <= 3 ? 1000 : 1250 + 250 * (b - 4); } },
    MN: { name: 'Minnesota', f: function (b) { return b <= 3 ? 1000 : b <= 5 ? 1500 : b <= 7 ? 2000 : b <= 9 ? 2500 : 2500 + 250 * (b - 9); } },
    MS: { name: 'Mississippi (no effluent filter)', f: function (b) { return b <= 2 ? 750 : b === 3 ? 900 : b === 4 ? 1200 : b === 5 ? 1500 : b === 6 ? 1800 : 1800 + 260 * (b - 6); } },
    NE: { name: 'Nebraska (UNL guidance)', f: function (b) { return b <= 3 ? 1000 : 1250 + 250 * (b - 4); }, whirl: 250 },
    NV: { name: 'Nevada', f: function (b) { return b <= 3 ? 1000 : b === 4 ? 1200 : b <= 6 ? 1500 : 1500 + 150 * (b - 6); } },
    NH: { name: 'New Hampshire', f: function (b) { return b <= 4 ? 1250 : 1250 + 250 * (b - 4); } },
    NY: { name: 'New York', f: function (b) { return b <= 3 ? 1000 : 1000 + 250 * (b - 3); }, dispBed: true },
    NC: { name: 'North Carolina', f: function (b) { return b <= 4 ? 1000 : b === 5 ? 1250 : null; } },
    OH: { name: 'Ohio', f: function (b) { return b <= 2 ? 1000 : b === 3 ? 1500 : b <= 5 ? 2000 : b === 6 ? 2500 : null; } },
    PA: { name: 'Pennsylvania (Penn State table)', f: function (b) { return b <= 3 ? 900 : b === 4 ? 1250 : b === 5 ? 1400 : 1400 + 150 * (b - 5); } },
    SC: { name: 'South Carolina', f: function (b) { return b <= 4 ? 1000 : 1000 + 250 * (b - 4); } },
    SD: { name: 'South Dakota', f: function (b) { return b <= 3 ? 1000 : 1000 + 250 * (b - 3); }, disp: 0.2 },
    TN: { name: 'Tennessee', f: function (b) { return b <= 2 ? 750 : b === 3 ? 900 : b === 4 ? 1000 : null; } },
    TX: { name: 'Texas (water-saving fixtures)', f: function (b) { return b <= 3 ? 750 : b === 4 ? 1000 : null; } },
    VA: { name: 'Virginia', f: function (b) { return b <= 2 ? 750 : b === 3 ? 900 : b === 4 ? 1200 : b === 5 ? 1500 : null; } },
    WA: { name: 'Washington', f: function (b) { return b <= 4 ? 1000 : 1000 + 250 * (b - 4); } }
  };
  var STD = [750, 900, 1000, 1250, 1500, 2000, 2500, 3000];
  var STATE_PAGES = { NC: 'north-carolina', FL: 'florida', PA: 'pennsylvania', MI: 'michigan', TX: 'texas', GA: 'georgia', NY: 'new-york', OH: 'ohio', VA: 'virginia', TN: 'tennessee', SC: 'south-carolina', WA: 'washington' };
  function size(f) {
    var code = val(f, 'state'), r = RULES[code] || RULES.typical, b = parseInt(val(f, 'beds'), 10), notes = [];
    var bb = b;
    if (val(f, 'disposal') && r.dispBed) { bb = b + 1; notes.push('Garbage grinder: this code counts it as one extra bedroom.'); }
    var v = r.f(bb);
    if (v === null) {
      out(f, '<p>For ' + b + ' bedroom' + (b > 1 ? 's' : '') + ' under the ' + r.name.split(' (')[0] + ' rule:</p>' +
        '<p class="calc-big">Sized by design flow</p><p class="calc-note">At this size the rule switches to a design-flow formula or a longer table that depends on fixtures or floor area. Your septic designer or county health department calculates it for the permit.</p>');
      return;
    }
    if (val(f, 'disposal') && !r.dispBed) {
      if (r.dispTable && r.dispTable[b]) { v = r.dispTable[b]; notes.push('Garbage grinder: this code has a separate, larger column for homes with one.'); }
      else if (r.disp) { v = v * (1 + r.disp); notes.push('Garbage disposal: +20% capacity' + (code === 'SD' ? ' (South Dakota rule).' : ' (South Dakota requires this; many other codes ask for more capacity too).')); }
      else notes.push('Garbage disposal: many codes add capacity or require an effluent filter. Ask your county; plan one size up.');
    }
    if (val(f, 'whirlpool')) {
      if (r.whirl) { v += r.whirl; notes.push('Whirlpool tub: +250 gallons (Nebraska guidance).'); }
      else notes.push('Large soaking or whirlpool tubs often require extra capacity. Check with your county.');
    }
    var buy = STD.filter(function (s) { return s >= v; })[0] || Math.ceil(v / 250) * 250;
    var link = f.getAttribute('data-state-links') && STATE_PAGES[code] ? '<p>See the full <a href="/states/' + STATE_PAGES[code] + '/">' + r.name.split(' (')[0] + ' septic requirements</a>.</p>' : '';
    out(f, '<p>Minimum liquid capacity for ' + b + ' bedroom' + (b > 1 ? 's' : '') + ' — ' + r.name + ':</p>' +
      '<p class="calc-big">' + gal(v) + '</p><p>Common tank size to buy: <strong>' + gal(buy) + '</strong></p>' +
      (notes.length ? '<ul><li>' + notes.join('</li><li>') + '</li></ul>' : '') + link +
      '<p class="calc-note">Minimums from state codes and extension guidance (see sources). Your county health department has the final say and may require more, two compartments or an effluent filter.</p>');
  }

  /* ---------- Tank volume from measurements ---------- */
  function tankvol(f) {
    var L = num(f, 'len'), W = num(f, 'wid'), D = num(f, 'dep'), round = val(f, 'shape') === 'round';
    var cuft = round ? Math.PI * Math.pow(L / 24, 2) * (D / 12) : (L / 12) * (W / 12) * (D / 12);
    var g = cuft * 7.48, std = [500, 750, 900, 1000, 1250, 1500, 2000, 2500, 3000];
    var near = std.reduce(function (a, b) { return Math.abs(b - g) < Math.abs(a - g) ? b : a; });
    out(f, '<p>Approximate liquid capacity:</p><p class="calc-big">' + gal(g) + '</p>' +
      '<p>Closest standard size: <strong>' + gal(near) + '</strong>. That is ' + Math.round(cuft) + ' cubic feet of liquid at 7.48 gallons per cubic foot.</p>' +
      '<p class="calc-note">Use inside dimensions and liquid depth only; the air space above the outlet does not count. Your pumping company can confirm the size from the gallons removed.</p>');
  }

  /* ---------- Drain field size (Nebraska Title 124 table, UNL Water) ---------- */
  var PERC_SQFT = { a: { r: '5–10', s: 165 }, b: { r: '11–20', s: 210 }, c: { r: '21–30', s: 250 }, d: { r: '31–40', s: 275 }, e: { r: '41–50', s: 330 }, f: { r: '51–60', s: 350 } };
  function dfsize(f) {
    var p = PERC_SQFT[val(f, 'perc')], b = parseInt(val(f, 'beds'), 10), w = num(f, 'width'), area = p.s * b;
    out(f, '<p>Trench bottom area for ' + b + ' bedroom' + (b > 1 ? 's' : '') + ' at ' + p.r + ' minutes per inch:</p>' +
      '<p class="calc-big">' + area.toLocaleString('en-US') + ' sq ft</p>' +
      '<p>That is about <strong>' + Math.ceil(area / w).toLocaleString('en-US') + ' linear feet</strong> of ' + w + '-ft-wide trench.</p>' +
      '<p class="calc-note">Uses ' + p.s + ' sq ft per bedroom from the Nebraska Title 124 table (UNL Water). Other states use different loading rates; your soil evaluation and county code set the final size. Soils faster than 5 or slower than 60 minutes per inch need a liner or an engineered system.</p>');
  }
  /* ---------- Pumping frequency (Mancl 1984 table, Ohio State / Oregon State) ---------- */
  var SIZES = [500, 750, 1000, 1500, 2000, 2500];
  var FREQ = {
    500: [5.8, 2.6, 1.5, 1.0, 0.7, 0.4, 0.3, 0.2, 0.1],
    750: [9.1, 4.2, 2.6, 1.8, 1.3, 1.0, 0.7, 0.6, 0.4],
    1000: [12.4, 5.9, 3.7, 2.6, 2.0, 1.5, 1.2, 1.0, 0.8],
    1500: [18.9, 9.1, 5.9, 4.2, 3.3, 2.6, 2.1, 1.8, 1.5],
    2000: [25.4, 12.4, 8.0, 5.9, 4.5, 3.7, 3.1, 2.6, 2.2],
    2500: [31.9, 15.6, 10.2, 7.5, 5.9, 4.8, 4.4, 4.0, 3.0]
  };
  function years(tank, people) {
    var p = Math.min(Math.max(people, 1), 9) - 1;
    if (tank <= 500) return FREQ[500][p];
    if (tank >= 2500) return FREQ[2500][p];
    for (var i = 0; i < SIZES.length - 1; i++) {
      var a = SIZES[i], b = SIZES[i + 1];
      if (tank >= a && tank <= b) { var t = (tank - a) / (b - a); return FREQ[a][p] + t * (FREQ[b][p] - FREQ[a][p]); }
    }
  }
  function fmtYears(y) {
    if (y < 1) return 'about every ' + Math.max(1, Math.round(y * 12)) + ' months';
    return 'every ' + (Math.round(y * 10) / 10) + ' years';
  }
  function frequency(f) {
    var tank = num(f, 'tank'), ppl = parseInt(val(f, 'people'), 10), y = years(tank, ppl), disp = val(f, 'disposal');
    var shown = Math.min(y, 5);
    var lo = tank * 0.23, hi = tank * 0.40;
    out(f, '<p>Estimated pumping interval for a ' + galA(tank) + ' tank and ' + ppl + ' ' + (ppl > 1 ? 'people' : 'person') + ':</p>' +
      '<p class="calc-big">' + fmtYears(y) + '</p>' +
      (y > 5 ? '<p>The formula says you could go longer, but have the tank <strong>inspected at least every 3 years</strong> (EPA) and pumped by about year 5 so sludge never passes into the drain field.</p>' : '') +
      (disp ? '<p><strong>You use a garbage disposal:</strong> the table assumes none. Plan to pump sooner than shown and have the sludge level measured at each inspection.</p>' : '') +
      '<p>Expected cost per pump-out: <strong>' + usd(lo) + ' – ' + usd(hi) + '</strong>, or roughly <strong>' + usd((lo + hi) / 2 / Math.max(shown, 1)) + ' per year</strong> set aside.</p>' +
      '<p class="calc-note">Interval from the Mancl (1984) table published by Ohio State and Oregon State extension: it keeps at least 24 hours of wastewater retention assuming 50% digestion of solids. Cost uses $0.23–$0.40 per gallon.</p>');
  }

  /* ---------- Pumping cost ---------- */
  function pumping(f) {
    var tank = num(f, 'tank'), lo = tank * 0.23, hi = tank * 0.40, extra = 0, extras = [];
    if (val(f, 'dig')) extras.push('Lid buried: digging to expose it usually adds to the bill; ask for a riser quote.');
    if (val(f, 'emergency')) { lo *= 1.25; hi *= 1.5; extras.push('Emergency or weekend call-outs typically carry a premium (estimate adds 25–50%).'); }
    out(f, '<p>Estimated cost to pump a ' + galA(tank) + ' tank:</p><p class="calc-big">' + usd(lo) + ' – ' + usd(hi) + '</p>' +
      '<p>National averages reported in 2025–2026 cluster around <strong>$420–$490</strong> per visit.</p>' +
      (extras.length ? '<ul><li>' + extras.join('</li><li>') + '</li></ul>' : '') +
      '<p class="calc-note">Based on typical rates of $0.23–$0.40 per gallon pumped. Disposal fees at the treatment plant and travel distance vary by area.</p>');
  }

  /* ---------- Drain field ---------- */
  var FIELD = { repair: { lo: 1000, hi: 5000, name: 'repair or rejuvenation' }, conventional: { lo: 3000, hi: 15000, name: 'conventional drain field replacement' }, engineered: { lo: 8000, hi: 20000, name: 'engineered / alternative drain field' }, mound: { lo: 10000, hi: 20000, name: 'mound drain field' } };
  var SOIL = { good: 0.85, average: 1, poor: 1.2 };
  function drainfield(f) {
    var t = FIELD[val(f, 'type')], k = BED[val(f, 'beds')] * SOIL[val(f, 'soil')] * REGION[val(f, 'region')];
    var lo = Math.max(t.lo * 0.8, t.lo * k), hi = t.hi * k;
    out(f, '<p>Estimated cost for a ' + t.name + ':</p><p class="calc-big">' + usd(lo) + ' – ' + usd(hi) + '</p>' +
      (val(f, 'tank') ? '<p>Replacing the tank at the same time typically adds <strong>$2,400 – $5,500</strong> for a standard tank (about $900–$1,500 for the tank plus $1,500–$4,000 to install it).</p>' : '') +
      '<p class="calc-note">From national ranges (HomeGuide, Angi) adjusted for home size, soil and region. A failed perc test or high water table can force a mound or engineered system.</p>');
  }

  /* ---------- Inspection ---------- */
  var INSP = { visual: { lo: 150, hi: 450, name: 'Routine maintenance inspection' }, full: { lo: 250, hi: 400, name: 'Full functional inspection' }, sale: { lo: 400, hi: 700, name: 'Real estate (pre-sale) inspection' }, camera: { lo: 400, hi: 900, name: 'Inspection with camera of the lines' } };
  function inspection(f) {
    var t = INSP[val(f, 'type')], lo = t.lo, hi = t.hi, tank = num(f, 'tank'), notes = [];
    if (val(f, 'pump')) { lo += tank * 0.23; hi += tank * 0.40; notes.push('Includes pumping the tank (' + usd(tank * 0.23) + ' – ' + usd(tank * 0.40) + '), which lets the inspector see the baffles and walls.'); }
    if (val(f, 'locate')) notes.push('If nobody knows where the tank is, locating and digging up the lid adds time; check county records for an as-built drawing first.');
    out(f, '<p>' + t.name + ':</p><p class="calc-big">' + usd(lo) + ' – ' + usd(hi) + '</p>' + (notes.length ? '<ul><li>' + notes.join('</li><li>') + '</li></ul>' : '') +
      '<p class="calc-note">National ranges from HomeGuide, Clever Real Estate and HomeAdvisor data. Some states and counties require an inspection at sale or on a fixed schedule.</p>');
  }

  /* ---------- Perc test ---------- */
  var PERC = { q: { lo: 150, hi: 250, holes: '1' }, h: { lo: 300, hi: 500, holes: '1–2' }, tq: { lo: 450, hi: 750, holes: '1–2' }, one: { lo: 600, hi: 900, holes: '2' } };
  function perc(f) {
    var t = PERC[val(f, 'lot')], lo = t.lo, hi = t.hi, eng = val(f, 'engineer');
    if (eng) { lo = Math.max(lo, 750); hi = Math.max(hi, 1900); }
    out(f, '<p>Estimated perc test cost (' + t.holes + ' test hole' + (t.holes === '1' ? '' : 's') + '):</p><p class="calc-big">' + usd(lo) + ' – ' + usd(hi) + '</p>' +
      (eng ? '<p>Includes a licensed engineer or soil scientist and a written report, which most counties require before issuing a septic permit.</p>' : '<p>Basic test digging only. Most permits also need a report from a licensed engineer or soil evaluator.</p>') +
      '<p class="calc-note">Hole-count pricing from Fixr; full-service range ($750–$1,900) from HomeAdvisor. Some counties perform the test themselves for a set fee.</p>');
  }

  var RUN = { tankvol: tankvol, dfsize: dfsize, install: install, size: size, frequency: frequency, pumping: pumping, drainfield: drainfield, inspection: inspection, perc: perc };
  function init() {
    document.querySelectorAll('form.calc[data-calc]').forEach(function (f) {
      var fn = RUN[f.getAttribute('data-calc')];
      if (!fn) return;
      var go = function () { try { fn(f); } catch (e) { out(f, '<p>Check the values above.</p>'); } };
      f.addEventListener('input', go); f.addEventListener('change', go);
      f.addEventListener('submit', function (e) { e.preventDefault(); go(); });
      go();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
