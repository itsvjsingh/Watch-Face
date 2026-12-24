// Red Slash. Made by tools/make_faces.py: change the layout there, not here.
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
    add(hmUI.widget.IMG_LEVEL, { x: 366, y: 40, image_array: seq('goal', 10), image_length: 10, type: hmUI.data_type.STEP, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 140, y: 120, src: 'slash_normal.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_TIME, { hour_startX: 60, hour_startY: 106, hour_array: seq('hour_normal', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 226, minute_startY: 246, minute_array: seq('minute_normal', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 180, y: 51, image_array: seq('battery_normal', 10), image_length: 10, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 226, y: 49, type: hmUI.data_type.BATTERY, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/pct.png', unit_tc: 'small_normal/pct.png', unit_en: 'small_normal/pct.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_LEVEL, { x: 306, y: 82, image_array: seq('weather_normal', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 350, y: 94, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', unit_sc: 'small_normal/deg.png', unit_tc: 'small_normal/deg.png', unit_en: 'small_normal/deg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_WEEK, { x: 328, y: 142, week_en: seq('week_normal', 7), week_tc: seq('week_normal', 7), week_sc: seq('week_normal', 7), show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { month_startX: 312, month_startY: 186, month_sc_array: seq('date_normal', 10), month_tc_array: seq('date_normal', 10), month_en_array: seq('date_normal', 10), month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 361, y: 186, src: 'date_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG_DATE, { day_startX: 374, day_startY: 186, day_sc_array: seq('date_normal', 10), day_tc_array: seq('date_normal', 10), day_en_array: seq('date_normal', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 52, y: 236, src: 'icons/normal_shoe.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 82, y: 237, type: hmUI.data_type.STEP, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 64, y: 272, src: 'icons/normal_heart.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 94, y: 273, type: hmUI.data_type.HEART, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 112, y: 370, src: 'icons/normal_sunrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 145, y: 372, type: hmUI.data_type.SUN_RISE, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 242, y: 370, src: 'icons/normal_moonrise.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.TEXT_IMG, { x: 275, y: 372, type: hmUI.data_type.SUN_SET, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', dot_image: 'small_normal/colon.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.ALTITUDE !== undefined) add(hmUI.widget.IMG, { x: 192, y: 412, src: 'icons/normal_peak.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.ALTITUDE !== undefined) add(hmUI.widget.TEXT_IMG, { x: 224, y: 412, type: hmUI.data_type.ALTITUDE, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.ALTITUDE === undefined) add(hmUI.widget.IMG, { x: 192, y: 412, src: 'icons/normal_flame.png', show_level: hmUI.show_level.ONLY_NORMAL })
    if (hmUI.data_type.ALTITUDE === undefined) add(hmUI.widget.TEXT_IMG, { x: 224, y: 412, type: hmUI.data_type.CAL, font_array: seq('small_normal', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_normal/none.png', negative_image: 'small_normal/neg.png', show_level: hmUI.show_level.ONLY_NORMAL })
    add(hmUI.widget.IMG, { x: 140, y: 120, src: 'slash_aod.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_TIME, { hour_startX: 60, hour_startY: 106, hour_array: seq('hour_aod', 10), hour_zero: 1, hour_space: 0, hour_align: hmUI.align.LEFT, minute_startX: 226, minute_startY: 246, minute_array: seq('minute_aod', 10), minute_zero: 1, minute_space: 0, minute_follow: 0, minute_align: hmUI.align.LEFT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 180, y: 51, image_array: seq('battery_aod', 10), image_length: 10, type: hmUI.data_type.BATTERY, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 226, y: 49, type: hmUI.data_type.BATTERY, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/pct.png', unit_tc: 'small_aod/pct.png', unit_en: 'small_aod/pct.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_LEVEL, { x: 306, y: 82, image_array: seq('weather_aod', 29), image_length: 29, type: hmUI.data_type.WEATHER_CURRENT, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 350, y: 94, type: hmUI.data_type.WEATHER_CURRENT, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', unit_sc: 'small_aod/deg.png', unit_tc: 'small_aod/deg.png', unit_en: 'small_aod/deg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_WEEK, { x: 328, y: 142, week_en: seq('week_aod', 7), week_tc: seq('week_aod', 7), week_sc: seq('week_aod', 7), show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { month_startX: 312, month_startY: 186, month_sc_array: seq('date_aod', 10), month_tc_array: seq('date_aod', 10), month_en_array: seq('date_aod', 10), month_zero: 1, month_space: 0, month_align: hmUI.align.LEFT, month_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 361, y: 186, src: 'date_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG_DATE, { day_startX: 374, day_startY: 186, day_sc_array: seq('date_aod', 10), day_tc_array: seq('date_aod', 10), day_en_array: seq('date_aod', 10), day_zero: 1, day_space: 0, day_align: hmUI.align.LEFT, day_is_character: false, show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 52, y: 236, src: 'icons/aod_shoe.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 82, y: 237, type: hmUI.data_type.STEP, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 64, y: 272, src: 'icons/aod_heart.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 94, y: 273, type: hmUI.data_type.HEART, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 112, y: 370, src: 'icons/aod_sunrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 145, y: 372, type: hmUI.data_type.SUN_RISE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.IMG, { x: 242, y: 370, src: 'icons/aod_moonrise.png', show_level: hmUI.show_level.ONAL_AOD })
    add(hmUI.widget.TEXT_IMG, { x: 275, y: 372, type: hmUI.data_type.SUN_SET, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: true, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', dot_image: 'small_aod/colon.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.ALTITUDE !== undefined) add(hmUI.widget.IMG, { x: 192, y: 412, src: 'icons/aod_peak.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.ALTITUDE !== undefined) add(hmUI.widget.TEXT_IMG, { x: 224, y: 412, type: hmUI.data_type.ALTITUDE, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.ALTITUDE === undefined) add(hmUI.widget.IMG, { x: 192, y: 412, src: 'icons/aod_flame.png', show_level: hmUI.show_level.ONAL_AOD })
    if (hmUI.data_type.ALTITUDE === undefined) add(hmUI.widget.TEXT_IMG, { x: 224, y: 412, type: hmUI.data_type.CAL, font_array: seq('small_aod', 10), h_space: 0, align_h: hmUI.align.LEFT, padding: false, invalid_image: 'small_aod/none.png', negative_image: 'small_aod/neg.png', show_level: hmUI.show_level.ONAL_AOD })
  },

  onDestroy() {}
})
