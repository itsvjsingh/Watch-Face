// Tide. Made by tools/tide/build.py from tools/tide/index.template.js: change it there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)
const D = Math.PI / 180

// ---------- the sun over the Mumbai region, good to a few minutes ----------
const LAT = 19.2 * D
const LON = 73.1
// the watch's own clock is taken as Indian time, so the sky always fits the time shown
const daysOf = t => (Date.UTC(t.year, t.month - 1, t.day, t.hour, t.minute) - 19800000) / 86400000 - 10957.5
// how high it stands, and whether it still climbs
const place = (d, l, b) => {
  const e = 23.44 * D
  const ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l))
  const dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l))
  const st = (280.16 + 360.9856235 * d + LON) * D
  return { high: Math.asin(Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(st - ra)) / D, rising: Math.sin(st - ra) < 0 }
}
const sunLon = d => {
  const m = (357.5291 + 0.98560028 * d) * D
  return m + (1.9148 * Math.sin(m) + 0.02 * Math.sin(2 * m)) * D + 102.9372 * D + Math.PI
}
const sunAt = d => {
  const p = place(d, sunLon(d), 0)
  return { high: p.high + (p.high < 11.4 ? 0.83 : 0), rising: p.rising } // the air lifts it near the edge
}
// how far the Moon is round: 0 new, 0.5 full
const moonAge = d => {
  const l = (218.316 + 13.176396 * d) * D + 6.289 * D * Math.sin((134.963 + 13.064993 * d) * D)
  const a = ((l - sunLon(d)) / (2 * Math.PI)) % 1
  return a < 0 ? a + 1 : a
}

// ---------- the tide at Mumbai, Apollo Bandar: metres above chart datum. To look at, not to steer by ----------
// each wave: degrees an hour, metres, degrees late (Indian time). The main four from the Admiralty Tide Tables as quoted in
// Current Science, the small four by the usual ratios
const WAVES = [[28.9841042, 1.23, 345, "M2"], [30.0, 0.48, 25, "S2"], [28.4397295, 0.2952, 326.01, "N2"], [30.0821373, 0.1306, 25.45, "K2"], [15.0410686, 0.42, 55, "K1"], [13.9430356, 0.2, 52, "O1"], [14.9589314, 0.126, 54.55, "P1"], [13.3986609, 0.04, 50, "Q1"]]
const minuteOf = t => Date.UTC(t.year, t.month - 1, t.day, t.hour, t.minute) / 60000 // Indian minutes
const tide = min => {
  const u = min - 330
  const T = (u / 1440 - 10957.5) / 36525
  const lst = 15 * ((((u % 1440) + 1440) % 1440) / 60)
  const s = 218.3164477 + 481267.88123421 * T
  const h = 280.46646 + 36000.76983 * T
  const p = 83.3532465 + 4069.0137287 * T
  const n = (125.04452 - 1934.136261 * T) * D
  const c = Math.cos(n)
  const e = Math.sin(n)
  const now = {
    M2: [2 * lst - 2 * s + 2 * h, 1 - 0.037 * c, -2.1 * e],
    S2: [2 * lst, 1, 0],
    N2: [2 * lst - 3 * s + 2 * h + p, 1 - 0.037 * c, -2.1 * e],
    K2: [2 * lst + 2 * h, 1.024 + 0.286 * c, -17.7 * e],
    K1: [lst + h + 90, 1.006 + 0.115 * c, -8.9 * e],
    O1: [lst - 2 * s + h + 270, 1.009 + 0.187 * c, 10.8 * e],
    P1: [lst - h + 270, 1, 0],
    Q1: [lst - 3 * s + h + p + 270, 1.009 + 0.187 * c, 10.8 * e]
  }
  return WAVES.reduce((sum, w) => sum + now[w[3]][1] * w[1] * Math.cos((now[w[3]][0] + now[w[3]][2] - (w[2] - 5.5 * w[0])) * D), 2.51)
}
// the next high or low water after this minute
const nextTurn = min => {
  let a = tide(min)
  let b = tide(min + 1)
  const rising = b > a
  let m = min
  while (m < min + 1500) {
    m += 10
    a = b
    b = tide(m + 1)
    if (b > a !== rising) break
  }
  let best = m - 20 > min ? m - 20 : min
  let top = tide(best)
  for (let q = best + 1; q <= m + 1; q++) {
    const h = tide(q)
    if (rising ? h > top : h < top) {
      top = h
      best = q
    }
  }
  return { at: best, metres: top, high: rising }
}

const PICS = [[[[-6, 0, 0], [-4, 1, 1], [-2, 2, 2], [-0.5, 3, 3], [1, 4, 4], [3, 5, 5], [5.5, 6, 6], [9, 7, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]], [[-6, 13, 0], [-4, 14, 1], [-2, 15, 2], [-0.5, 16, 3], [1, 17, 4], [3, 18, 5], [5.5, 19, 6], [9, 20, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]]], [[[-6, 0, 0], [-4, 1, 1], [-2, 2, 2], [-0.5, 3, 3], [1, 4, 4], [3, 5, 5], [5.5, 6, 6], [9, 7, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]], [[-6, 21, 0], [-4, 22, 1], [-2, 23, 2], [-0.5, 24, 3], [1, 25, 4], [3, 26, 5], [5.5, 27, 6], [9, 28, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]]], [[[-6, 0, 0], [-4, 1, 1], [-2, 2, 2], [-0.5, 3, 3], [1, 4, 4], [3, 5, 5], [5.5, 6, 6], [9, 7, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]], [[-6, 29, 0], [-4, 30, 1], [-2, 31, 2], [-0.5, 32, 3], [1, 33, 4], [3, 34, 5], [5.5, 35, 6], [9, 36, 7], [14, 8, 8], [22, 9, 9], [34, 10, 10], [50, 11, 11], [70, 12, 12]]]] // for each season, morning and evening: the sun's height, its sky and its water
const FAR = [0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 8, 8, 8, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39] // the moving sea that goes with each sky
const NIGHT = -7 // below this the Moon lights the sea
const DATE = [[[186, 227, 252], [183, 224, 249], [186, 227, 252], [184, 225, 250], [181, 222, 247], [183, 224, 249], [184, 225, 250]], [[185, 226, 251], [183, 224, 249], [185, 226, 251], [183, 224, 249], [180, 221, 246], [182, 223, 248], [184, 225, 250]], [[183, 224, 249], [180, 221, 246], [182, 223, 248], [181, 222, 247], [177, 218, 243], [179, 220, 245], [181, 222, 247]], [[184, 225, 250], [181, 222, 247], [184, 225, 250], [182, 223, 248], [179, 220, 245], [181, 222, 247], [183, 224, 249]], [[183, 224, 249], [180, 221, 246], [183, 224, 249], [181, 222, 247], [178, 219, 244], [180, 221, 246], [181, 222, 247]], [[186, 227, 252], [183, 224, 249], [186, 227, 252], [184, 225, 250], [181, 222, 247], [182, 223, 248], [184, 225, 250]], [[187, 228, 253], [184, 225, 250], [187, 228, 253], [185, 226, 251], [182, 223, 248], [184, 225, 250], [185, 226, 251]], [[184, 225, 250], [181, 222, 247], [183, 224, 249], [182, 223, 248], [178, 219, 244], [180, 221, 246], [182, 223, 248]], [[185, 226, 251], [183, 224, 249], [185, 226, 251], [183, 224, 249], [180, 221, 246], [182, 223, 248], [184, 225, 250]], [[184, 225, 250], [181, 222, 247], [184, 225, 250], [182, 223, 248], [179, 220, 245], [181, 222, 247], [182, 223, 248]], [[183, 224, 249], [181, 222, 247], [183, 224, 249], [181, 222, 247], [178, 219, 244], [180, 221, 246], [182, 223, 248]], [[184, 225, 250], [181, 222, 247], [184, 225, 250], [182, 223, 248], [179, 220, 245], [181, 222, 247], [182, 223, 248]]] // where weekday, day and month stand, by month and weekday
const WIDE = {"n": 12, "colon": 7, "dot": 7, "m": 17, "HIGH": 44, "LOW": 39, "place": 41} // how wide the parts of the tide line are
const every = f => Array.from({ length: 29 }, (_, i) => f(i))
const MOVE_FOR = 6000 // milliseconds of movement each time the wrist comes up
let made = []
let moving = [] // the far sea and the edge of the water
let stopper = null
let paused = false
let closed = false // the watch has put the face away: change nothing any more
let clock = null
let still = null // the time under water at rest
let swaying = [] // the same four digits, moving
let swayer = null
let guests = {} // the animal swimming past and the birds flying past
let guest = null // the one of the two that is out now
let kind = null // which one: its name, light, place and pictures
const KINDS = {"fish": [236, 82, 12, 1], "turtle": [150, 112, 16, 3], "orca": [250, 112, 16, 2], "flamingo": [262, 112, 16, 1], "egret": [240, 112, 16, 1]} // width, height, pictures, how many beats each stays
const LIGHTS = ["l", "l", "l", "l", "l", "d", "d", "d", "d", "d", "d", "d", "d", "n", "n", "n"] // for each water: sun up, sun low or night
const ORDER = ['orca', 'turtle', 'fish'] // one minute in every four has a visitor; the next smaller where the water is too low, birds where it is too low for all
const guestFor = v => {
  const t = clock || { hour: 12, minute: 0 }
  const line = 100 + 4 * v.level
  const four = Math.floor((t.hour * 60 + t.minute) / 4)
  if ((t.hour * 60 + t.minute) % 4 !== (four * 3 + Math.floor(four / 5)) % 4) return null // only the water
  for (let i = four % 3; i < 3; i++) {
    const [w, h, n, stay] = KINDS[ORDER[i]]
    const room = 334 - h - line - 8
    if (room >= 0) return { path: `life/${ORDER[i]}_${LIGHTS[v.water]}`, w, n, stay, y: Math.round(line + 8 + room * 0.4) }
  }
  if (LIGHTS[v.water] === 'n') return null
  const bird = v.month >= 6 && v.month <= 10 ? 'egret' : 'flamingo' // the flamingos are at Mumbai from about November to May
  const [w, , n, stay] = KINDS[bird]
  return { path: `life/${bird}_${LIGHTS[v.water]}`, w, n, stay, y: 98, sky: true }
}
const PLACES = [['hour', 62], ['hour', 62 + 74], ['min', 256], ['min', 256 + 74]]
const digitsNow = () => {
  const h = clock ? clock.hour : 12
  const m = clock ? clock.minute : 0
  return [Math.floor(h / 10), h % 10, Math.floor(m / 10), m % 10]
}
let minute = null

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    const w = hmUI.createWidget(type, options)
    made.push(w)
    return w
  } catch (e) {
    console.log('item left out: ' + e)
    return null
  }
}
const gone = w => {
  try {
    if (w) hmUI.deleteWidget(w)
  } catch (e) {
    console.log('not taken away: ' + e)
  }
}
const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })


let turn = null
// what decides the picture: the water's height, the sun's height, the season, the Moon, the date
const look = t => {
  const d = daysOf(t)
  const min = minuteOf(t)
  const tilt = Math.sin(((d - 79.8) / 365.2422) * 2 * Math.PI) * 23.44
  const sun = sunAt(d)
  const age = moonAge(d)
  const full = (1 - Math.cos(age * 2 * Math.PI)) / 2
  const bright = full < 0.25 ? 0 : full < 0.7 ? 1 : 2
  const list = PICS[tilt < -11.7 ? 0 : tilt > 11.7 ? 2 : 1][sun.rising ? 0 : 1]
  const pic = sun.high < NIGHT ? [0, 37 + bright, 13 + bright] : list.reduce((a, b) => (Math.abs(b[0] - sun.high) < Math.abs(a[0] - sun.high) ? b : a))
  if (!turn || min > turn.at || turn.at - min > 1500 || turn.from > min) {
    turn = nextTurn(min)
    turn.from = min
  }
  const level = Math.max(0, Math.min(55 - 1, Math.round(((632 - 88 * tide(min)) / 2 - 100) / 4)))
  const v = { sky: pic[1], water: pic[2], level, up: sun.high > 0, phase: Math.round(age * 16) % 16, month: t.month, day: t.day, turn: turn.at }
  v.key = Object.values(v).join()
  v.night = sun.high < -4
  v.next = turn
  v.x = DATE[t.month - 1][(new Date(Date.UTC(t.year, t.month - 1, t.day)).getUTCDay() + 6) % 7]
  return v
}

// The watch wants this order: start, pause, resume, pause ... (never start after pause)
const stopped = w => {
  try {
    return !!w.getProperty(hmUI.prop.ANIM_IS_STOP)
  } catch (e) {
    return false
  }
}
const isOn = w => {
  try {
    return !!w.getProperty(hmUI.prop.ANIM_IS_RUNINNG)
  } catch (e) {
    return !paused
  }
}
const tell = (w, what) => {
  try {
    w.setProperty(hmUI.prop.ANIM_STATUS, hmUI.anim_status[what])
  } catch (e) {
    console.log('movement: ' + e)
  }
}
const film = (y, path, fps, size, level) => moving.push(add(hmUI.widget.IMG_ANIM, { x: 0, y, anim_path: path, anim_prefix: 'f', anim_ext: 'png', anim_fps: fps, anim_size: size, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: level }))
// the time under water sways twice through its pictures, then the watch's own still one takes over again
const calm = () => {
  if (swayer) timer.stopTimer(swayer)
  swayer = null
  if (still) still.setProperty(hmUI.prop.VISIBLE, true)
  swaying.forEach(w => w.setProperty(hmUI.prop.VISIBLE, false))
  if (guest) guest.setProperty(hmUI.prop.VISIBLE, false)
  guest = null
}
const SWIM = 128 // beats an animal takes to cross
const sway = v => {
  calm()
  if (!still) return
  let n = 0
  const show = () => {
    const now = digitsNow()
    swaying.forEach((w, i) => w.setProperty(hmUI.prop.MORE, { x: PLACES[i][1], y: 68, src: `wet_${PLACES[i][0]}/${(n / 2) % 24}_${now[i]}.png` }))
  }
  kind = guestFor(v)
  guest = kind ? (kind.sky ? guests.sky : guests.sea) : null
  const swim = () => guest.setProperty(hmUI.prop.MORE, { x: Math.round(kind.w * -0.55 + ((466 + kind.w * 0.55) * n) / SWIM), y: kind.y + Math.round(3 * Math.sin(n / 14)), src: `${kind.path}/${Math.floor(n / kind.stay) % kind.n}.png` })
  show()
  swaying.forEach(w => w.setProperty(hmUI.prop.VISIBLE, true))
  still.setProperty(hmUI.prop.VISIBLE, false)
  if (kind) {
    swim()
    guest.setProperty(hmUI.prop.VISIBLE, true)
  }
  swayer = timer.createTimer(62, 62, () => {
    if (closed) return
    try {
      n++
      if (n >= (kind ? SWIM : 4 * 24)) {
        calm()
        return
      }
      if (kind) swim()
      if (n === 4 * 24) {
        still.setProperty(hmUI.prop.VISIBLE, true)
        swaying.forEach(w => w.setProperty(hmUI.prop.VISIBLE, false))
      } else if (n < 4 * 24 && n % 2 === 0) show()
    } catch (e) {
      console.log('sway: ' + e)
      calm()
    }
  })
}
const start = v => {
  try {
    sway(v)
  } catch (e) {
    console.log('sway: ' + e)
  }
  try {
    if (stopper) timer.stopTimer(stopper)
    stopper = null
    moving = moving.filter(w => w)
    if (!moving.length) return
    if (paused) moving.forEach(w => stopped(w) || tell(w, 'RESUME'))
    paused = false
    moving.forEach(w => isOn(w) || tell(w, 'START')) // the watch itself stopped it while the screen was off
    stopper = timer.createTimer(MOVE_FOR, 0, () => {
      timer.stopTimer(stopper)
      stopper = null
      moving.forEach(w => isOn(w) && tell(w, 'PAUSE'))
      paused = true
    })
  } catch (e) {
    console.log('movement: ' + e)
  }
}

const draw = v => {
  const N = hmUI.show_level.ONLY_NORMAL
  const A = hmUI.show_level.ONAL_AOD
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })

  // l: n the normal screen, d the always-on one: the same things in the same places
  const face = (show, l) => {
    const num = (type, x, y, font, more) => {
      if (hmUI.data_type[type] === undefined) return
      return add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: show, ...more })
    }
    const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })
    const left = hmUI.align.LEFT
    const lv = l === 'n' ? v.level : Math.min(Math.ceil(55 / 2) - 1, Math.round(v.level / 2))
    const y = 100 + 4 * (l === 'n' ? lv : lv * 2) // where the water meets the glass

    const big = path => Array.from({ length: 10 }, (_, i) => `${path}_${i}.png`)
    const time = (h, m) => add(hmUI.widget.IMG_TIME, { hour_startX: 62, hour_startY: 68, hour_array: big(h), hour_zero: 1, hour_space: 0, hour_align: left, minute_startX: 256, minute_startY: 68, minute_array: big(m), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: left, show_level: show })
    if (l === 'n') {
      // first the water, then the time as it looks through the water, then the sky over what stands out of it
      for (let b = 0; b < 3; b++) if (y - 10 + b * 125 < 466) img(show, 0, y - 10 + b * 125, `water/${v.water}_${b}.png`)
      guests.sea = img(show, 0, 68, 'none.png') // behind the time
      guests.sea.setProperty(hmUI.prop.VISIBLE, false)
      still = time('wet_hour/0', 'wet_min/0')
      const now = digitsNow()
      swaying = PLACES.map(([who, px], i) => img(show, px, 68, `wet_${who}/0_${now[i]}.png`))
      swaying.forEach(w => w.setProperty(hmUI.prop.VISIBLE, false)) // only while they move
      for (let b = 0; b < 3; b++) if (y - 330 + (b + 1) * 110 > 0) img(show, 0, y - 330 + b * 110, `sky/${v.sky}_${b}.png`)
      film(y - 32, `far/${FAR[v.sky]}`, 8, 24, show) // the sea out to the horizon, behind the time
      guests.sky = img(show, 0, 68, 'none.png')
      guests.sky.setProperty(hmUI.prop.VISIBLE, false)
      img(show, 0, 0, 'head.png')
    }
    time(`hour_${l}/${lv}`, `min_${l}/${lv}`)
    img(show, 0, y - 12, l === 'n' ? `rim/${v.water}.png` : 'rim/dim.png')
    if (l === 'n') {
      // the waves rolling over the time
      film(y - 32, `move/${v.water}`, 8, 24, show)
    }
    if (l === 'n') img(show, 0, 294, 'foot.png')
    img(show, 212, 68, `scale_${l}/${lv}.png`)
    if (l === 'n') add(hmUI.widget.IMG_TIME, { second_startX: 223, second_startY: y - 12, second_array: seq('sec', 10), second_zero: 1, second_space: 0, second_align: left, show_level: show })

    // the next high or low water: its time and its height
    const at = new Date(v.next.at * 60000)
    const two = n => (n < 10 ? '0' : '') + n
    const part = c => (c === ':' ? ['colon', WIDE.colon] : c === '.' ? ['dot', WIDE.dot] : [c, WIDE.n])
    const text = s => s.split('').map(c => [`n27_${l}/${part(c)[0]}.png`, part(c)[1], 337])
    const name = v.next.high ? 'HIGH' : 'LOW'
    const line = [[`sign_${l}/${v.next.high ? 'up' : 'down'}.png`, 26, 340], [`word_${l}/${name}.png`, WIDE[name] + 5, 337], ...text(`${two(at.getUTCHours())}:${two(at.getUTCMinutes())}`), ['', 10, 0], ...text(Math.max(0, v.next.metres).toFixed(1)), ['', 3, 0], [`n27_${l}/m.png`, WIDE.m + 9, 337], [`word_${l}/place.png`, WIDE.place, 345]]
    let x = Math.round(233 - line.reduce((s, q) => s + q[1], 0) / 2)
    line.forEach(([src, w, top]) => {
      if (src) img(show, x, top, src)
      x += w
    })

    // the same weather with the sun by day and tonight's Moon after dark, whichever of the two the watch names
    const icon = i => {
      const day = { 26: 0, 27: 1, 28: 3 }[i]
      const night = { 0: 26, 1: 27, 3: 28, 26: 26, 27: 27, 28: 28 }[i]
      if (v.up) return `weather_${l}/${day === undefined ? i : day}.png`
      return night ? `moon_${l}/${v.phase}_${night}.png` : `weather_${l}/${i}.png`
    }
    add(hmUI.widget.IMG_LEVEL, { x: 193, y: 6, image_array: every(i => icon(i)), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: show })
    num('WEATHER_CURRENT', 238, 14, 'n23', unit(`n23_${l}/deg.png`))
    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x: v.x[0], y: 41, week_en: week, week_tc: week, week_sc: week, show_level: show })
    const days = seq(`n23_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: v.x[1], day_startY: 41, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: left, day_is_character: false, show_level: show })
    const months = seq(`month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: v.x[2], month_startY: 41, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: left, month_is_character: true, show_level: show })

    img(show, 112, 374, `sign_${l}/heart.png`)
    num('HEART', 138, 373, 'n23')
    img(show, 184, 374, `sign_${l}/foot.png`)
    num('STEP', 210, 373, 'n23')
    add(hmUI.widget.IMG_LEVEL, { x: 281, y: 374, image_array: seq(`batt_${l}`, 12), image_length: 12, type: hmUI.data_type.BATTERY, show_level: show })
    num('BATTERY', 306, 373, 'n23', unit(`n23_${l}/pct.png`))
    if (l === 'n') {
      img(show, v.up ? 145 : 140, 403, `word_${l}/${v.up ? 'SUNSET' : 'SUNRISE'}.png`)
      num(v.up ? 'SUN_SET' : 'SUN_RISE', 194, 403, 'n19', { dot_image: `n19_${l}/colon.png`, padding: true })
      img(show, 252, 403, `word_${l}/SpO2.png`)
      num('SPO2', 286, 403, 'n19', unit(`n19_${l}/pct.png`))
    }
  }

  face(N, 'n')
  face(A, 'd')

  // a touch opens the watch's own page
  const tap = (type, x, y, w, h) => {
    if (hmUI.widget.IMG_CLICK === undefined || hmUI.data_type[type] === undefined) return
    add(hmUI.widget.IMG_CLICK, { x, y, w, h, src: 'none.png', type: hmUI.data_type[type], show_level: N })
  }
  tap('WEATHER_CURRENT', 185, 2, 100, 38)
  tap('HEART', 108, 366, 70, 34)
  tap('STEP', 180, 366, 94, 34)
  tap('SPO2', 248, 401, 76, 32)
}

WatchFace({
  onInit() {},

  build() {
    closed = false
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    clock = time
    let last = look(read(time))
    draw(last)
    start(last)

    const redraw = v => {
      last = { key: '' } // if the drawing fails, the next look at the watch tries again
      if (swayer) timer.stopTimer(swayer)
      swayer = null
      still = null
      guest = null
      guests = {}
      swaying = []
      moving = [] // another picture: take the old one away and draw the new one
      const old = made
      made = []
      old.forEach(gone)
      paused = false
      draw(v)
      last = v
      start(v)
    }
    // only by the minute and when the wrist comes up
    const update = () => {
      if (closed) return
      try {
        const v = look(read(time))
        if (v.key !== last.key) redraw(v)
      } catch (e) {
        console.log('picture not changed: ' + e)
      }
    }
    minute = () => update()
    try {
      time.addEventListener(time.event.MINUTEEND, minute)
      hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {
        resume_call() {
          if (closed) return
          update()
          start(last)
        }
      })
    } catch (e) {
      console.log('no updates: ' + e)
    }
  },

  onDestroy() {
    closed = true
    try {
      if (stopper) timer.stopTimer(stopper)
      if (swayer) timer.stopTimer(swayer)
      if (clock && clock.removeEventListener) clock.removeEventListener(clock.event.MINUTEEND, minute)
    } catch (e) {
      console.log('' + e)
    }
  }
})
