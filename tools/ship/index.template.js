// Deep Sea. Made by tools/ship/build.py from tools/ship/index.template.js: change it there, not here.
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
const phaseOf = t => {
  const alt = sunAlt(daysOf(t))
  return alt < -7 ? 'night' : alt > 9 ? 'day' : t.hour < 12 ? 'dawn' : 'dusk'
}
const weekOf = t => {
  const d = new Date(Date.UTC(t.year, t.month - 1, t.day))
  d.setUTCDate(d.getUTCDate() + 4 - (d.getUTCDay() || 7)) // the Thursday of the same week decides
  return Math.ceil(((d - Date.UTC(d.getUTCFullYear(), 0, 1)) / 86400000 + 1) / 7)
}
const zoneOf = bpm => (bpm >= 160 ? 4 : bpm >= 140 ? 3 : bpm >= 120 ? 2 : bpm >= 100 ? 1 : 0)

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    return hmUI.createWidget(type, options)
  } catch (e) {
    console.log('item left out: ' + e)
  }
}
const read = time => ({ year: time.year, month: time.month, day: time.day, hour: time.hour, minute: time.minute })

WatchFace({
  onInit() {},

  build() {
    const NORMAL = hmUI.show_level.ONLY_NORMAL
    const AOD = hmUI.show_level.ONAL_AOD
    let time = { year: 2026, month: 12, day: 25, hour: 12, minute: 0, event: {}, addEventListener() {} }
    let heart = {}
    try {
      time = hmSensor.createSensor(hmSensor.id.TIME)
    } catch (e) {
      console.log('no clock: ' + e)
    }
    try {
      heart = hmSensor.createSensor(hmSensor.id.HEART)
    } catch (e) {
      console.log('no heart: ' + e)
    }
    // pictures the code itself changes: [what is on, widget, how to work it out]
    const live = []
    const img = (level, x, y, src) => add(hmUI.widget.IMG, { x, y, src, show_level: level })
    const follow = (level, x, y, work) => {
      const src = work(read(time))
      live.push({ src, work, widget: img(level, x, y, src) })
    }
    const face = (level, l) => {
      // a live number; left out when the watch does not know its type
      const num = (type, x, y, font, more) => {
        if (hmUI.data_type[type] === undefined) return
        add(hmUI.widget.TEXT_IMG, { x, y, type: hmUI.data_type[type], font_array: seq(`${font}_${l}`, 10), h_space: 0, align_h: more && more.w ? hmUI.align.CENTER_H : hmUI.align.LEFT, padding: false, invalid_image: `${font}_${l}/none.png`, negative_image: `${font}_${l}/neg.png`, show_level: level, ...more })
      }
      const unit = src => ({ unit_sc: src, unit_tc: src, unit_en: src })
      const bar = (type, x, y, dir, n) => {
        if (hmUI.data_type[type] === undefined) return
        add(hmUI.widget.IMG_LEVEL, { x, y, image_array: seq(`${dir}_${l}`, n), image_length: n, type: hmUI.data_type[type], show_level: level })
      }
      bar('STEP', 0, 250, 'steps', 20)
      bar('BATTERY', 326, 250, 'battery', 20)
      add(hmUI.widget.IMG_TIME, { hour_startX: @HX, hour_startY: @TY, hour_array: seq('time', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: @MX, minute_startY: @TY, minute_array: seq('time', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: level })
      const week = seq(`week_${l}`, 7)
      add(hmUI.widget.IMG_WEEK, { x: 318, y: 215, week_en: week, week_tc: week, week_sc: week, show_level: level })
      const days = seq(`n25_${l}`, 10)
      add(hmUI.widget.IMG_DATE, { day_startX: 318, day_startY: 242, day_sc_array: days, day_tc_array: days, day_en_array: days, day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: level })
      const months = seq(`month_${l}`, 12)
      add(hmUI.widget.IMG_DATE, { month_startX: @MOX, month_startY: 242, month_sc_array: months, month_tc_array: months, month_en_array: months, month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: true, show_level: level })
      follow(level, @WX, 272, t => `n13_${l}/${Math.floor(weekOf(t) / 10)}.png`)
      follow(level, @WX2, 272, t => `n13_${l}/${weekOf(t) % 10}.png`)
      num('STEP', 65, 331, 'n26', { w: 90 })
      num('CAL', 111, 372, 'n17')
      num('HEART', 312, 331, 'n26', { w: 84, ...unit(`bpm_${l}.png`) })
      follow(level, 315, 361, () => `zone_${l}/${zoneOf(heart.last || 0)}.png`)
      num('SPO2', 328, 372, 'n16', unit(`n16_${l}/pct.png`))
      add(hmUI.widget.IMG_LEVEL, { x: 176, y: 309, image_array: seq(`weather_${l}`, 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: level })
      num('WEATHER_CURRENT', 222, 312, 'n34', { w: 72, ...unit(`n34_${l}/deg.png`) })
      num('WEATHER_HIGH', 192, 353, 'n17', unit(`n17_${l}/deg.png`))
      num('WEATHER_LOW', 245, 353, 'n17', unit(`n17_${l}/deg.png`))
      num('UVI', 209, 375, 'n17')
      bar('UVI', 245, 379, 'uv', 5)
      num('BATTERY', 217, 405, 'n22', unit(`n22_${l}/pct.png`))
      num('SUN_RISE', 189, 432, 'n14', { dot_image: `n14_${l}/colon.png`, padding: true })
      num('SUN_SET', 254, 432, 'n14', { dot_image: `n14_${l}/colon.png`, padding: true })
    }

    follow(NORMAL, 0, 0, t => `sea/${phaseOf(t)}.png`)
    face(NORMAL, 'n')
    img(AOD, 0, 0, 'sea/dim.png')
    face(AOD, 'd')

    const update = () => {
      const t = read(time)
      live.forEach(q => {
        try {
          const src = q.work(t)
          if (src === q.src) return
          q.widget.setProperty(hmUI.prop.MORE, { src })
          q.src = src
        } catch (e) {
          console.log('not changed: ' + e)
        }
      })
    }
    try {
      time.addEventListener(time.event.MINUTEEND, update)
      hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, { resume_call: update })
    } catch (e) {
      console.log('no updates: ' + e)
    }
  },

  onDestroy() {}
})
