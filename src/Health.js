// Scoring and diagnosis. ES5 only: the car's QML engine is Qt 5.1. No I/O here.
// A reading that is null or missing is "off" (not checked). It is never healthy.

var LOW_TIRE_MBAR = 2250; // first guess, about 32.6 psi. Compare with the door sticker.
var OFF = "off", OK = "ok", WARN = "warn", BAD = "bad";
var WHEELS = ["Front left", "Front right", "Rear left", "Rear right"]; // order not verified in this car
var OBD_SYSTEMS = ["Engine", "Ignition", "Fuel system", "Battery", "Exhaust"];
var NEVER_READ = ["Transmission", "Brakes and ABS", "Airbags"]; // until a source is proven

// The words for each code are those of docs/prototype.html. A new code needs a source: see CLAUDE.md.
var CODES = {
  P0111: { system: "Engine", level: WARN, points: 12, name: "Intake air temperature reading looks wrong",
    urgency: "Check soon. Usually fine to keep driving if the car runs normally.",
    meaning: "The engine computer gets a signal from the intake air temperature sensor, but the value does not make sense next to its other readings.",
    causes: ["Worn or dirty intake air temperature sensor", "Loose or corroded sensor connector", "Clogged air filter or an intake leak"],
    first: ["Look at the air filter and the intake hoses", "After a cold night, compare intake, coolant and outside temperature. They should be close",
      "If intake is the odd one out, check its connector, then the sensor"] },
  P0302: { system: "Ignition", level: BAD, points: 40, name: "Cylinder 2 is misfiring",
    urgency: "If the engine light is flashing, stop driving. Unburned fuel can ruin the catalytic converter.",
    meaning: "Cylinder 2 is not burning its fuel properly on some strokes.",
    causes: ["Worn spark plug", "Failing ignition coil", "Fuel injector or compression problem"],
    first: ["Swap the coil from cylinder 2 with another cylinder", "Scan again. If the code follows the coil, replace the coil", "If not, check the spark plug next"] },
  P0562: { system: "Battery", level: WARN, points: 18, name: "System voltage is low",
    urgency: "Check this week. The car may not start.",
    meaning: "The engine computer has seen less voltage than it needs.",
    causes: ["Aging battery", "Battery drained while parked", "Charging fault or poor cable connection"],
    first: ["Have the battery load tested", "Check the voltage with the engine running", "If it does not rise, have the charging system checked"] }
};

// What the unit itself gives, in its own order. Which number is which door or window is not verified in this car, so they have no corner here.
var PARTS = ["Door 1", "Door 2", "Door 3", "Door 4", "Tailgate", "Window 1", "Window 2", "Window 3", "Window 4", "Roof"];
var DOORS = 5; // the first five

function known(v) { return typeof v === "number" && isFinite(v); }
function psi(mbar) { return Math.round(mbar / 68.9476); }
function worse(a, b) { var r = { off: 0, ok: 1, warn: 2, bad: 3 }; return r[b] > r[a] ? b : a; }

// The names of the parts from..to that are open; [] if all were seen and are shut; null if that is not known. seen and open have a bit for each part.
function openParts(seen, open, from, to) {
  var names = [], all = true;
  for (var i = from; i < to; i++) {
    if (!(seen >> i & 1)) all = false;
    else if (open >> i & 1) names.push(PARTS[i]);
  }
  return names.length || all ? names : null;
}
function partsText(names) { return names === null ? "Not checked" : names.length ? names.join(", ") + " open" : "Closed"; }

// car: what the program tells the page, { tires: [mbar x4], seen, open, range, fuelLast, fuelAverage }. Anything unknown is -1.
function fromCar(car) { return { tires: car.tires, open: openParts(car.seen, car.open, 0, DOORS), obd: null, cornersUnsure: true }; }

// Fuel use comes in tenths of a litre for 100 km. US gallons.
function mpg(tenths) { return known(tenths) && tenths > 0 ? Math.round(2352.15 / tenths) + " mpg" : "Not checked"; }
function rangeText(n) { return known(n) && n > 0 ? n + " (miles or km not known)" : "Not checked"; }
function tiresText(tires) {
  var t = [], any = false;
  for (var i = 0; i < tires.length; i++) { any = any || tires[i].psi !== null; t.push(tires[i].psi === null ? "–" : tires[i].psi); }
  return any ? t.join(", ") + " psi" : "Not checked";
}
function nowLines(car) {
  return [["Range", rangeText(car.range)], ["Fuel use, latest", mpg(car.fuelLast)], ["Fuel use, average", mpg(car.fuelAverage)],
    ["Doors and tailgate", partsText(openParts(car.seen, car.open, 0, DOORS))], ["Windows", partsText(openParts(car.seen, car.open, DOORS, 9))],
    ["Roof", partsText(openParts(car.seen, car.open, 9, 10))], ["Fuel level", "Not checked"], ["Battery", "Not checked"], ["Mileage", "Not checked"]];
}

// reading: { tires: [mbar x4] | null, open: ["Tailgate"] | null, obd: { codes: ["P0111"] } | null, cornersUnsure: true for the car's own tires }
function assess(reading) {
  var r = reading || {}, systems = {}, issues = [], i, score = null;
  var scanned = !!(r.obd && r.obd.codes instanceof Array);
  for (i = 0; i < OBD_SYSTEMS.length; i++) systems[OBD_SYSTEMS[i]] = scanned ? OK : OFF;

  var got = 0, low = false, tires = [];
  for (i = 0; i < 4; i++) {
    var p = r.tires ? r.tires[i] : null;
    var read = known(p) && p > 0; // 0 means no reading, not a flat tire
    tires.push({ psi: read ? psi(p) : null, low: read && p < LOW_TIRE_MBAR });
    if (!read) continue;
    got++;
    if (p < LOW_TIRE_MBAR) {
      low = true;
      var who = r.cornersUnsure ? "A" : WHEELS[i];
      var look = r.cornersUnsure ? ["Check all four tires. The app shows this one at the " + WHEELS[i].toLowerCase() + ", but the corners are not confirmed on this car"] : [];
      issues.push({ id: "tire" + i, system: "Tires", level: WARN, points: 10, name: who + " tire is low, " + psi(p) + " psi",
        brief: who + " tire at " + psi(p) + " psi", urgency: "Add air soon.", meaning: "", causes: ["Slow leak", "Cold weather"],
        first: look.concat(["Fill it to the pressure on the driver's door sticker", "Check again tomorrow. If it drops again, look for a puncture"]) });
    }
  }
  systems.Tires = low ? WARN : got === 4 ? OK : OFF;
  systems.Doors = r.open instanceof Array ? (r.open.length ? WARN : OK) : OFF; // shown, never scored
  for (i = 0; i < NEVER_READ.length; i++) systems[NEVER_READ[i]] = OFF;

  if (scanned) {
    var seen = {};
    for (i = 0; i < r.obd.codes.length; i++) {
      var id = r.obd.codes[i];
      if (seen.hasOwnProperty(id)) continue;
      seen[id] = true;
      var c = CODES.hasOwnProperty(id) ? CODES[id] : { system: "Engine", level: WARN, points: 10, name: "Unknown code " + id,
        urgency: "Look this code up before driving far.", meaning: "", causes: [], first: ["Write down the code and any warning lights"], unknown: true };
      systems[c.system] = worse(systems[c.system], c.level);
      issues.push({ id: id, system: c.system, level: c.level, points: c.points, name: c.name, urgency: c.urgency, meaning: c.meaning,
        brief: c.unknown ? c.name : id + ", " + c.name.charAt(0).toLowerCase() + c.name.slice(1), causes: c.causes, first: c.first, unknown: !!c.unknown });
    }
    score = 100;
    for (i = 0; i < issues.length; i++) score -= issues[i].points;
    if (score < 0) score = 0;
  }
  issues.sort(function (a, b) { return b.points - a.points || (a.id < b.id ? -1 : 1); });

  var unchecked = [], total = 0;
  for (var k in systems) { total++; if (systems[k] === OFF) unchecked.push(k); }
  return { score: score, systems: systems, issues: issues, unchecked: unchecked, checked: total - unchecked.length, total: total,
    scanned: scanned, tires: tires };
}

// The worst thing known. Without fault codes "no problem seen" is not "ok".
function level(a) {
  var w = OFF;
  for (var k in a.systems) w = worse(w, a.systems[k]);
  return w === OK && !a.scanned ? OFF : w;
}

function headline(a) {
  var w = level(a), n = a.issues.length;
  if (w === BAD) return "Act on this now";
  if (w === WARN) return n === 0 ? "Something is open" : n === 1 ? "One thing to check" : n + " things to check";
  if (w === OK) return "No issues found";
  return a.checked ? "Engine not checked" : "Nothing checked yet";
}

function subline(a) {
  return a.score === null ? "Plug in the adapter to get a score" : a.checked + " of " + a.total + " systems checked";
}

function stateText(system, state) {
  if (state === OFF) return "Not checked";
  if (system === "Doors") return state === OK ? "Closed" : "Open";
  if (state === OK) return system === "Tires" ? "Normal" : "No faults";
  return state === BAD ? "Act now" : "Check soon";
}

if (typeof module !== "undefined") module.exports = { assess: assess, psi: psi, CODES: CODES, level: level, headline: headline, subline: subline, stateText: stateText,
  fromCar: fromCar, openParts: openParts, partsText: partsText, tiresText: tiresText, rangeText: rangeText, mpg: mpg, nowLines: nowLines };
