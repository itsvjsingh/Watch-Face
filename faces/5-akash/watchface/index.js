// Akash. Made by tools/akash/build.py from tools/akash/index.template.js: change it there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)
const D = Math.PI / 180

// ---------- sun and moon over the Mumbai region, good to a few minutes ----------
const LAT = 19.2 * D
const LON = 73.1
// the watch's own clock is taken as Indian time, so the sky always fits the time shown
const daysOf = t => (Date.UTC(t.year, t.month - 1, t.day, t.hour, t.minute) - 19800000) / 86400000 - 10957.5
const altitude = (d, l, b) => {
  const e = 23.44 * D
  const ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l))
  const dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l))
  const st = (280.16 + 360.9856235 * d + LON) * D
  return Math.asin(Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(st - ra)) / D
}
const sunLon = d => {
  const m = (357.5291 + 0.98560028 * d) * D
  return m + (1.9148 * Math.sin(m) + 0.02 * Math.sin(2 * m)) * D + 102.9372 * D + Math.PI
}
const moonLon = d => (218.316 + 13.176396 * d) * D + 6.289 * D * Math.sin((134.963 + 13.064993 * d) * D)
const moonLat = d => 5.128 * D * Math.sin((93.272 + 13.22935 * d) * D)
const sunAlt = d => altitude(d, sunLon(d), 0) + 0.83
const moonAlt = d => altitude(d, moonLon(d), moonLat(d)) - 0.1
const moonAge = d => {
  const a = ((moonLon(d) - sunLon(d)) / (2 * Math.PI)) % 1
  return a < 0 ? a + 1 : a
}
// how far along its way across the sky (0-1), or -1 when it is down
const STEP = 4 / 1440
const along = (alt, d) => {
  if (alt(d) < 0) return -1
  let a = d
  let b = d
  for (let i = 0; i < 250 && alt(a) > 0; i++) a -= STEP
  for (let i = 0; i < 250 && alt(b) > 0; i++) b += STEP
  return (d - a) / (b - a)
}
const place = k => ({ x: 62 + 342 * k, y: 200 - 130 * Math.sin(Math.PI * k) })

// ---------- which scene ----------
const themeOf = t => {
  if (t.month === 12 && t.day >= 18 && t.day <= 25) return { name: 'christmas', note: 25 - t.day }
  if (t.month === 12 && t.day >= 26) return { name: 'newyear', note: 32 - t.day }
  if (t.month === 1 && t.day === 1) return { name: 'newyear', note: 0 }
  return { name: 'winter', note: -1 }
}
const phaseOf = (alt, hour) => (alt < -8 ? 'night' : alt < 0.4 ? (hour < 12 ? 'dawn' : 'dusk') : alt < 9 ? 'low' : 'day')
// the moving part: folder, frames, place, speed
const MOVES = {
  snow: { n: 16, x: 0, y: 0, fps: 10 },
  fire: { n: 20, x: 0, y: 0, fps: 10 },
  torch: { n: 8, x: 176, y: 70, fps: 8 },
  birds: { n: 8, x: 306, y: 82, fps: 8 }
}
const moveOf = (theme, phase) => {
  const dark = phase !== 'low' && phase !== 'day'
  if (theme === 'christmas') return 'snow'
  if (theme === 'newyear') return dark ? 'fire' : ''
  return dark ? 'torch' : 'birds'
}
const MOVE_FOR = 5000 // milliseconds of movement each time the wrist comes up

let made = []
let moving = null
let stopper = null
let paused = false

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    const w = hmUI.createWidget(type, options)
    made.push(w)
    return w
  } catch (e) {
    console.log('item left out: ' + e)
  }
}
const change = (w, options) => {
  try {
    if (w) w.setProperty(hmUI.prop.MORE, options)
  } catch (e) {
    console.log('not changed: ' + e)
  }
}
const show = (w, on) => {
  try {
    if (w) w.setProperty(hmUI.prop.VISIBLE, on)
  } catch (e) {
    console.log('not shown: ' + e)
  }
}

const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })

// everything the sky needs for this minute
const look = t => {
  const d = daysOf(t)
  const alt = sunAlt(d)
  const theme = themeOf(t)
  const phase = phaseOf(alt, t.hour)
  const sun = along(sunAlt, d)
  const moon = along(moonAlt, d)
  const age = moonAge(d)
  const lit = (1 - Math.cos(2 * Math.PI * age)) / 2
  const s = place(sun)
  const m = place(moon)
  const dark = phase === 'night' || phase === 'dawn' || phase === 'dusk'
  const a = ((90 + (t.hour * 60 + t.minute) / 4) * D)
  const box = (src, x, y, w, on) => ({ on, o: { x: Math.round(x - w / 2), y: Math.round(y - w / 2), w, h: w, src } })
  const face = `${Math.round(age * 30) % 30}.png`
  const up = moon >= 0 && lit > 0.02
  return {
    key: theme.name,
    note: theme.note,
    phase,
    move: moveOf(theme.name, phase),
    sky: { on: true, o: { x: 0, y: 0, w: 466, h: 236, src: `sky/${theme.name}_${phase}.png` } },
    hills: { on: true, o: { x: 0, y: 56, w: 466, h: 206, src: `hills/${theme.name}_${phase}.png` } },
    sun: box(phase === 'day' ? 'sun_high.png' : 'sun_low.png', s.x, s.y, 220, sun >= 0),
    glow: box(`glow/${lit > 0.7 ? 2 : lit > 0.35 ? 1 : 0}.png`, m.x, m.y, 220, up && dark),
    moon: box(`moon_${dark ? 'night' : 'day'}/${face}`, m.x, m.y, 56, up),
    now: box('now_n.png', 233 + 228 * Math.cos(a), 233 + 228 * Math.sin(a), 28, true),
    dimSun: box('sun_dim.png', s.x, s.y, 56, sun >= 0),
    dimMoon: box(`moon_dim/${face}`, m.x, m.y, 56, up && sun < 0),
    dimNow: box('now_d.png', 233 + 228 * Math.cos(a), 233 + 228 * Math.sin(a), 28, true)
  }
}

// The watch wants this order: start, pause, resume, pause ... (never start after pause)
const stopped = () => {
  try {
    return !!moving.getProperty(hmUI.prop.ANIM_IS_STOP)
  } catch (e) {
    return false
  }
}
const isOn = () => {
  try {
    return !!moving.getProperty(hmUI.prop.ANIM_IS_RUNINNG)
  } catch (e) {
    return !paused
  }
}
const tell = what => {
  try {
    moving.setProperty(hmUI.prop.ANIM_STATUS, hmUI.anim_status[what])
  } catch (e) {
    console.log('movement: ' + e)
  }
}
const start = () => {
  try {
    if (stopper) timer.stopTimer(stopper)
    stopper = null
    if (!moving) return
    if (paused && !stopped()) tell('RESUME')
    paused = false
    if (!isOn()) tell('START') // the watch itself stopped it while the screen was off
    stopper = timer.createTimer(MOVE_FOR, 0, () => {
      timer.stopTimer(stopper)
      stopper = null
      if (moving && isOn()) tell('PAUSE')
      paused = true
    })
  } catch (e) {
    console.log('movement: ' + e)
  }
}

const draw = v => {
  const w = {}
  const th = v.key
  const N = hmUI.show_level.ONLY_NORMAL
  const A = hmUI.show_level.ONAL_AOD
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })
  const sky = (name, level) => {
    w[name] = add(hmUI.widget.IMG, { ...v[name].o, show_level: level })
    if (!v[name].on) show(w[name], false)
  }
  // a live number; left out when the watch does not know its type
  const num = (level, type, x, y, font, unit) => {
    if (hmUI.data_type[type] === undefined) return
    const o = { x, y, type: hmUI.data_type[type], font_array: seq(font, 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: `${font}/none.png`, negative_image: `${font}/neg.png`, show_level: level }
    if (unit) {
      o.unit_sc = o.unit_tc = o.unit_en = `${font}/${unit}.png`
    }
    add(hmUI.widget.TEXT_IMG, o)
  }
  const clock = (level, l) => {
    const o = { hour_startX: 54, hour_startY: 212, hour_array: seq(`${th}/hour_${l}`, 10), hour_zero: 1, hour_space: -22, hour_align: hmUI.align.LEFT, minute_startX: 242, minute_startY: 212, minute_array: seq(`min_${l}`, 10), minute_zero: 1, minute_space: -22, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: level }
    add(hmUI.widget.IMG_TIME, o)
    img(level, 210, 240, `colon_${l}.png`)
  }
  const date = (level, l, x, y, step, day) => {
    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x, y, week_en: week, week_tc: week, week_sc: week, show_level: level })
    const days = seq(`${th}/date_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: x + step, day_startY: y, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: level })
    const months = seq(`${th}/month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: x + step + day, month_startY: y, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: true, show_level: level })
  }
  const level10 = (type, x, dir) => {
    add(hmUI.widget.IMG_LEVEL, { x, y: 256, image_array: seq(`${th}/${dir}`, 10), image_length: 10, type: hmUI.data_type[type], show_level: N })
  }
  const weather = (level, l, x, y) => {
    add(hmUI.widget.IMG_LEVEL, { x, y, image_array: seq(`weather_${l}`, 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: level })
  }

  // the picture
  sky('sky', N)
  sky('sun', N)
  sky('glow', N)
  sky('moon', N)
  sky('hills', N)
  img(N, 0, 262, `low/${th}.png`)
  if (v.move) {
    const m = MOVES[v.move]
    moving = add(hmUI.widget.IMG_ANIM, { x: m.x, y: m.y, anim_path: `move/${v.move}`, anim_prefix: 'f', anim_ext: 'png', anim_fps: m.fps, anim_size: m.n, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: N })
  }
  img(N, 0, 0, 'ring.png')
  sky('now', N)
  level10('STEP', 0, 'steps')
  level10('BATTERY', 346, 'battery')

  // the numbers
  clock(N, 'n')
  date(N, 'n', 66, 337, 49, 29)
  weather(N, 'n', 204, 331)
  num(N, 'WEATHER_CURRENT', 242, 337, 'num20_n', 'deg')
  img(N, 291, 337, 'up.png')
  num(N, 'WEATHER_HIGH', 305, 337, 'num20_n')
  img(N, 335, 337, 'down.png')
  num(N, 'WEATHER_LOW', 349, 337, 'num20_n')
  img(N, 101, 370, `${th}/icons/shoe.png`)
  num(N, 'STEP', 127, 371, 'num21_n')
  img(N, 205, 370, `${th}/icons/heart.png`)
  num(N, 'HEART', 232, 371, 'num21_n')
  img(N, 278, 370, `${th}/icons/bolt.png`)
  num(N, 'BATTERY', 301, 371, 'num21_n', 'pct')
  img(N, 134, 404, `${th}/icons/flame.png`)
  num(N, 'CAL', 157, 404, 'num18_n')
  img(N, 208, 404, `${th}/icons/spo2.png`)
  num(N, 'SPO2', 231, 404, 'num18_n', 'pct')
  img(N, 284, 404, `${th}/icons/uv.png`)
  num(N, 'UVI', 307, 404, 'num18_n')

  // the dim screen: lines, moon and the few things needed at a glance
  sky('dimSun', A)
  sky('dimMoon', A)
  img(A, 0, 56, `dim/${th}.png`)
  sky('dimNow', A)
  clock(A, 'd')
  date(A, 'd', 74, 343, 58, 34)
  weather(A, 'd', 246, 337)
  num(A, 'WEATHER_CURRENT', 292, 343, 'num24_d', 'deg')
  img(A, 88, 383, 'icons_d/shoe.png')
  num(A, 'STEP', 115, 383, 'num23_d')
  img(A, 196, 383, 'icons_d/heart.png')
  num(A, 'HEART', 223, 383, 'num23_d')
  img(A, 273, 383, 'icons_d/bolt.png')
  num(A, 'BATTERY', 297, 383, 'num23_d', 'pct')
  if (v.note >= 0) {
    add(hmUI.widget.IMG, { x: NOTE[th][0][v.note], y: 434, src: `${th}/note_n/${v.note}.png`, show_level: N })
    add(hmUI.widget.IMG, { x: NOTE[th][1][v.note], y: 427, src: `${th}/note_d/${v.note}.png`, show_level: A })
  }
  return w
}
const NOTE = {"christmas": [[183, 178, 174, 174, 174, 174, 174, 174], [174, 169, 164, 164, 164, 164, 164, 164]], "newyear": [[185, 180, 176, 176, 176, 176, 176], [177, 172, 166, 166, 166, 166, 166]]}

WatchFace({
  onInit() {},

  build() {
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    let last = look(read(time))
    let w = draw(last)
    start()

    const update = () => {
      try {
        const v = look(read(time))
        if (v.key !== last.key || v.note !== last.note || v.move !== last.move) {
          moving = null // another scene: take the old one away and draw the new one
          made.forEach(x => hmUI.deleteWidget(x))
          made = []
          paused = false
          w = draw(v)
          start()
        } else {
          Object.keys(w).forEach(k => {
            if (!v[k].on) return show(w[k], false)
            if (JSON.stringify(v[k].o) !== JSON.stringify(last[k].o)) change(w[k], v[k].o)
            if (!last[k].on) show(w[k], true)
          })
        }
        last = v
      } catch (e) {
        console.log('sky not moved: ' + e)
      }
    }
    try {
      time.addEventListener(time.event.MINUTEEND, update)
      hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {
        resume_call() {
          update()
          start()
        }
      })
    } catch (e) {
      console.log('no updates: ' + e)
    }
  },

  onDestroy() {
    try {
      if (stopper) timer.stopTimer(stopper)
    } catch (e) {
      console.log('' + e)
    }
  }
})
