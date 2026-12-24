// Field Log. Made by tools/make_faces.py: change the layout there, not here.
const seq = (dir, n) => Array.from({ length: n }, (_, i) => `${dir}/${i}.png`)

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {
  try {
    return hmUI.createWidget(type, options)
  } catch (e) {
    console.log('item left out: ' + e)
  }
}

WatchFace({
  onInit() {},

  build() {
    add(hmUI.widget.IMG, { x: 0, y: 0, src: 'bg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 80, y: 10, image_array: seq('battery_normal', 5), image_length: 5, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 196, y: 46, src: 'icons/normal_bolt.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 222, y: 46, type: hmUI.data_type.BATTERY, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/pct.png', unit_tc: 'small_normal/pct.png', unit_en: 'small_normal/pct.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_WEEK, { x: 64, y: 88, week_en: seq('week_normal', 7), week_tc: seq('week_normal', 7), week_sc: seq('week_normal', 7), show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { day_startX: 152, day_startY: 88, day_sc_array: seq('small_normal', 10), day_tc_array: seq('small_normal', 10), day_en_array: seq('small_normal', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 191, y: 88, src: 'small_normal/dot.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { month_startX: 206, month_startY: 88, month_sc_array: seq('small_normal', 10), month_tc_array: seq('small_normal', 10), month_en_array: seq('small_normal', 10), month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 52, hour_startY: 125, hour_array: seq('time_normal', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 200, minute_startY: 125, minute_array: seq('time_normal', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 182, y: 122, src: 'colon_normal.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 352, y: 110, image_array: seq('weather_normal', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 354, y: 170, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/deg.png', unit_tc: 'small_normal/deg.png', unit_en: 'small_normal/deg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 50, y: 214, src: 'label_normal_DISTANCE.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 214, type: hmUI.data_type.DISTANCE, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/dot.png', unit_sc: 'unit_normal_KM.png', unit_tc: 'unit_normal_KM.png', unit_en: 'unit_normal_KM.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 50, y: 246, src: 'label_normal_HEART.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 246, type: hmUI.data_type.HEART, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'unit_normal_BPM.png', unit_tc: 'unit_normal_BPM.png', unit_en: 'unit_normal_BPM.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.READINESS !== undefined) add(hmUI.widget.IMG, { x: 50, y: 278, src: 'label_normal_READINESS.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.READINESS !== undefined) add(hmUI.widget.TEXT_IMG, { x: 296, y: 278, type: hmUI.data_type.READINESS, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/pct.png', unit_tc: 'small_normal/pct.png', unit_en: 'small_normal/pct.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.READINESS === undefined) add(hmUI.widget.IMG, { x: 50, y: 278, src: 'label_normal_STEP.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.READINESS === undefined) add(hmUI.widget.TEXT_IMG, { x: 296, y: 278, type: hmUI.data_type.STEP, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 50, y: 310, src: 'label_normal_CAL.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 310, type: hmUI.data_type.CAL, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 98, y: 357, src: 'icons/normal_sunrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 128, y: 357, type: hmUI.data_type.SUN_RISE, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 238, y: 357, src: 'icons/normal_moonrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 268, y: 357, type: hmUI.data_type.SUN_SET, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 110, y: 390, src: 'curve_normal.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 80, y: 10, image_array: seq('battery_aod', 5), image_length: 5, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 196, y: 46, src: 'icons/aod_bolt.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 222, y: 46, type: hmUI.data_type.BATTERY, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/pct.png', unit_tc: 'small_aod/pct.png', unit_en: 'small_aod/pct.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_WEEK, { x: 64, y: 88, week_en: seq('week_aod', 7), week_tc: seq('week_aod', 7), week_sc: seq('week_aod', 7), show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { day_startX: 152, day_startY: 88, day_sc_array: seq('small_aod', 10), day_tc_array: seq('small_aod', 10), day_en_array: seq('small_aod', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 191, y: 88, src: 'small_aod/dot.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { month_startX: 206, month_startY: 88, month_sc_array: seq('small_aod', 10), month_tc_array: seq('small_aod', 10), month_en_array: seq('small_aod', 10), month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_TIME, { hour_startX: 52, hour_startY: 125, hour_array: seq('time_aod', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 200, minute_startY: 125, minute_array: seq('time_aod', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 182, y: 122, src: 'colon_aod.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 352, y: 110, image_array: seq('weather_aod', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 354, y: 170, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/deg.png', unit_tc: 'small_aod/deg.png', unit_en: 'small_aod/deg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 50, y: 214, src: 'label_aod_DISTANCE.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 214, type: hmUI.data_type.DISTANCE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/dot.png', unit_sc: 'unit_aod_KM.png', unit_tc: 'unit_aod_KM.png', unit_en: 'unit_aod_KM.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 50, y: 246, src: 'label_aod_HEART.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 246, type: hmUI.data_type.HEART, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'unit_aod_BPM.png', unit_tc: 'unit_aod_BPM.png', unit_en: 'unit_aod_BPM.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.READINESS !== undefined) add(hmUI.widget.IMG, { x: 50, y: 278, src: 'label_aod_READINESS.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.READINESS !== undefined) add(hmUI.widget.TEXT_IMG, { x: 296, y: 278, type: hmUI.data_type.READINESS, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/pct.png', unit_tc: 'small_aod/pct.png', unit_en: 'small_aod/pct.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.READINESS === undefined) add(hmUI.widget.IMG, { x: 50, y: 278, src: 'label_aod_STEP.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.READINESS === undefined) add(hmUI.widget.TEXT_IMG, { x: 296, y: 278, type: hmUI.data_type.STEP, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 50, y: 310, src: 'label_aod_CAL.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 296, y: 310, type: hmUI.data_type.CAL, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 98, y: 357, src: 'icons/aod_sunrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 128, y: 357, type: hmUI.data_type.SUN_RISE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 238, y: 357, src: 'icons/aod_moonrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 268, y: 357, type: hmUI.data_type.SUN_SET, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 110, y: 390, src: 'curve_aod.png', show_level: hmUI.show_level.ONAL_AOD })
    try {
    // the dot on the sun curve: where the day is between sunrise and sunset
    const time = hmSensor.createSensor(hmSensor.id.TIME)
    const dot = add(hmUI.widget.IMG, { x: 0, y: 0, src: 'sun_dot.png', show_level: hmUI.show_level.ONLY_NORMAL })
    const move = () => {
      let rise = 6 * 60
      let set = 18 * 60
      try {
        const day = hmSensor.createSensor(hmSensor.id.WEATHER).getForecastWeather().tideData.data[0]
        rise = day.sunrise.hour * 60 + day.sunrise.minute
        set = day.sunset.hour * 60 + day.sunset.minute
      } catch (e) {
        console.log('no sunrise data yet')
      }
      const k = (time.hour * 60 + time.minute - rise) / (set - rise)
      const up = k >= 0 && k <= 1
      dot.setProperty(hmUI.prop.VISIBLE, up)
      if (up) {
        dot.setProperty(hmUI.prop.MORE, {
          x: Math.round(128 + 210 * k - 8),
          y: Math.round(440 - 42 * Math.sin(Math.PI * k) - 8)
        })
      }
    }
    move()
    time.addEventListener(time.event.MINUTEEND, move)
    hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, { resume_call: move })
    } catch (e) {
      console.log('sun curve left out: ' + e)
    }
  },

  onDestroy() {}
})
