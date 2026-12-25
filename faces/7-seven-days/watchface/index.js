// Seven Days. Made by tools/week/build.py from tools/week/index.template.js: change it there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)
const D = Math.PI / 180

// ---------- the sun over the Mumbai region, good to a few minutes ----------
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
const sunAlt = d => altitude(d, sunLon(d), 0) + 0.83
// how far the Moon is round: 0 new, 0.5 full
const moonAge = d => {
  const l = (218.316 + 13.176396 * d) * D + 6.289 * D * Math.sin((134.963 + 13.064993 * d) * D)
  const a = ((l - sunLon(d)) / (2 * Math.PI)) % 1
  return a < 0 ? a + 1 : a
}

// where each day's moving part goes
const BOXES = [{"x": 2, "y": 0}, {"x": 0, "y": 229}, {"x": 21, "y": 268}, {"x": 0, "y": 0}, {"x": 1, "y": 0}, {"x": 0, "y": 0}, {"x": 0, "y": 0}]
const MOVE_FOR = 6000 // milliseconds of movement each time the wrist comes up
let made = []
let moving = null
let stopper = null
let paused = false
let heart = {}
let weather = {}
let hearts = [] // the heart rate in each of its colours, only one of them shown
let heartIcon = null
let zone = 0
let beatLine = null // the heart line at night: from 40 to 180 beats
let beatStep = 0
const stepOf = bpm => Math.max(0, Math.min(15, Math.round(((bpm - 40) / 140) * 16) - 1))
const zoneOf = bpm => (bpm >= 160 ? 4 : bpm >= 140 ? 3 : bpm >= 120 ? 2 : bpm >= 100 ? 1 : 0)

// the watch's own weather numbers: which are rain, and which heavy rain
const LIGHT = [1, 5, 7, 12, 19, 27]
const HEAVY = [10, 15, 18, 20, 21, 24]
const rainOf = i => (HEAVY.includes(i) ? 2 : LIGHT.includes(i) ? 1 : 0)
const raining = () => {
  try {
    let i = weather.curAirIconIndex
    if (typeof i !== 'number') i = weather.getForecastWeather().forecastData.data[0].index
    return rainOf(i)
  } catch (e) {
    return 0
  }
}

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
const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })

// what decides the picture: the day, light or dark, the next sun event and the Moon
const look = t => {
  const d = daysOf(t)
  const alt = sunAlt(d)
  const v = { day: (new Date(Date.UTC(t.year, t.month - 1, t.day)).getUTCDay() + 6) % 7, night: alt < -5, sun: alt > 0 ? 'SUN_SET' : 'SUN_RISE', phase: Math.round(moonAge(d) * 16) % 16, rain: raining(), quiet: t.hour >= 22 || t.hour < 6 }
  v.key = [v.day, v.night, v.sun, v.phase, v.rain, v.quiet].join()
  return v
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

const colour = () => {
  const b = stepOf(heart.last || 0)
  if (beatLine && b !== beatStep) {
    try {
      beatLine.setProperty(hmUI.prop.MORE, { src: `beat_q/${b}.png` })
      beatStep = b
    } catch (e) {
      console.log('heart line: ' + e)
    }
  }
  const z = zoneOf(heart.last || 0)
  if (z === zone) return
  try {
    hearts[z].setProperty(hmUI.prop.VISIBLE, true)
    hearts[zone].setProperty(hmUI.prop.VISIBLE, false)
    heartIcon.setProperty(hmUI.prop.MORE, { src: `heart/${z}.png` })
    zone = z
  } catch (e) {
    console.log('heart colour: ' + e)
  }
}

const draw = v => {
  beatLine = null
  const N = hmUI.show_level.ONLY_NORMAL
  const A = hmUI.show_level.ONAL_AOD
  const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })
  // l: n the normal screen, d the dim one, q the dim one at night: only time, heart rate and battery
  const face = (level, l) => {
    const digits = l === 'q' ? 'time_q' : 'time'
    // a live number; left out when the watch does not know its type
    const num = (type, x, y, font, more) => {
      if (hmUI.data_type[type] === undefined) return
      return add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: more && more.w ? hmUI.align.CENTER_H : hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: level, ...more })
    }
    const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })
    const deg = font => unit(`${font}_${l}/deg.png`)
    const bar = (type, x, y, dir) => add(hmUI.widget.IMG_LEVEL, { x, y, image_array: seq(`${dir}_${l}`, 16), image_length: 16, type: hmUI.data_type[type], show_level: level })
    const time = { hour_startX: 201, hour_startY: 194, hour_array: seq(digits, 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 302, minute_startY: 194, minute_array: seq(digits, 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: level }
    if (l === 'n') Object.assign(time, { second_startX: 400, second_startY: 205, second_array: seq('sec', 10), second_zero: 1, second_space: 0, second_follow: 0, second_align: hmUI.align.LEFT })
    add(hmUI.widget.IMG_TIME, time)
    if (l === 'q') {
      bar('BATTERY', 8, 262, 'battery')
      beatStep = stepOf(heart.last || 0)
      beatLine = img(level, 312, 22, `beat_q/${beatStep}.png`)
      num('HEART', 380, 133, 'n28', { w: 50 })
      num('BATTERY', 161, 383, 'n23', unit(`n23_${l}/pct.png`))
      return
    }
    bar('STEP', 312, 22, 'steps')
    bar('BATTERY', 8, 262, 'battery')

    // the weather, with the Moon as it is tonight; after dark the sun pictures give way to the Moon
    const sky = seq(`weather_${l}`, 29)
    ;[26, 27, 28].forEach(i => {
      sky[i] = `moon_${l}/${v.phase}_${i}.png`
    })
    if (v.night) {
      sky[0] = sky[26]
      sky[1] = sky[27]
      sky[3] = sky[28]
    }
    add(hmUI.widget.IMG_LEVEL, { x: 179, y: 27, image_array: sky, image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: level })

    const week = seq(`week_${l}`, 7)
    add(hmUI.widget.IMG_WEEK, { x: 9, y: 207, week_en: week, week_tc: week, week_sc: week, show_level: level })
    const days = seq(`n21_${l}`, 10)
    add(hmUI.widget.IMG_DATE, { day_startX: 54, day_startY: 240, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: level })
    const months = seq(`month_${l}`, 12)
    add(hmUI.widget.IMG_DATE, { month_startX: 81, month_startY: 240, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: true, show_level: level })

    num('WEATHER_CURRENT', 285, 49, 'n46', { w: 84, ...deg('n46') })
    num('WEATHER_HIGH', 279, 115, 'n20', deg('n20'))
    num('WEATHER_LOW', 335, 115, 'n20', deg('n20'))
    num('UVI', 281, 140, 'n20')
    num('SPO2', 336, 141, 'n19', unit(`n19_${l}/pct.png`))
    if (l === 'd') num('HEART', 380, 133, 'n28', { w: 50 })
    else {
      zone = zoneOf(heart.last || 0)
      heartIcon = img(level, 393, 110, `heart/${zone}.png`)
      hearts = [0, 1, 2, 3, 4].map(i => {
        const w = num('HEART', 380, 133, 'n28', { w: 50, font_array: seq(`heart/${i}`, 10), invalid_image: `heart/${i}/none.png`, negative_image: `heart/${i}/neg.png` })
        if (w && i !== zone) w.setProperty(hmUI.prop.VISIBLE, false)
        return w
      })
    }
    num('BATTERY', 161, 383, 'n23', unit(`n23_${l}/pct.png`))
    num('STEP', 284, 287, 'n24', unit(`unit_${l}/STEPS.png`))
    num('DISTANCE', 284, 318, 'n24', { dot_image: `n24_${l}/dot.png`, ...unit(`unit_${l}/KM.png`) })
    num('CAL', 284, 349, 'n24', unit(`unit_${l}/KCAL.png`))
    num(v.sun, 284, 380, 'n24', { dot_image: `n24_${l}/colon.png`, ...unit(`unit_${l}/${v.sun === 'SUN_SET' ? 'SUNSET' : 'SUNRISE'}.png`), padding: true })
  }

  img(N, 0, 0, `day/n${v.day}.png`)
  // in the rain only the rain moves: one movement at a time keeps the watch smooth
  const film = (at, path, fps, n) => add(hmUI.widget.IMG_ANIM, { ...at, anim_path: path, anim_prefix: 'f', anim_ext: 'png', anim_fps: fps, anim_size: n, repeat_count: 0, anim_repeat: true, anim_status: hmUI.anim_status ? hmUI.anim_status.START : 1, show_level: N })
  if (!v.rain) moving = film(BOXES[v.day], `move/${v.day}`, 10, 20)
  if (v.night) img(N, 0, 0, 'night.png') // moonlight over the landscape
  add(hmUI.widget.IMG_LEVEL, { x: 0, y: 0, image_array: Array.from({ length: 29 }, (_, i) => `glass/${rainOf(i)}.png`), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: N }) // drops on the glass
  if (v.rain) moving = film({ x: 0, y: 0 }, `rain/${v.rain}`, 12, 16)
  img(N, 138, 384, 'bolt.png')
  face(N, 'n')
  img(A, 0, 0, `day/${v.quiet ? 'q' : 'd'}${v.day}.png`)
  face(A, v.quiet ? 'q' : 'd')

  // a touch opens the watch's own page
  const tap = (type, x, y, w, h) => {
    if (hmUI.widget.IMG_CLICK === undefined || hmUI.data_type[type] === undefined) return
    add(hmUI.widget.IMG_CLICK, { x, y, w, h, src: 'tap.png', type: hmUI.data_type[type], show_level: N })
  }
  tap('WEATHER_CURRENT', 180, 28, 190, 76)
  tap('HEART', 380, 108, 60, 60)
  tap('STEP', 250, 287, 170, 27)
}

WatchFace({
  onInit() {},

  build() {
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    try {
      heart = hmSensor.createSensor(hmSensor.id.HEART)
      heart.addEventListener(heart.event.LAST, colour)
    } catch (e) {
      console.log('no heart: ' + e)
    }
    try {
      weather = hmSensor.createSensor(hmSensor.id.WEATHER)
    } catch (e) {
      console.log('no weather: ' + e)
    }
    let last = look(read(time))
    draw(last)
    start()

    const update = () => {
      try {
        colour()
        const v = look(read(time))
        if (v.key === last.key) return
        last = v
        moving = null // another picture: take the old one away and draw the new one
        made.forEach(x => x && hmUI.deleteWidget(x))
        made = []
        paused = false
        draw(v)
        start()
      } catch (e) {
        console.log('picture not changed: ' + e)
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
