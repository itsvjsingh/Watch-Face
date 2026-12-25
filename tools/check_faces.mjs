// Runs each face's code against a stand-in for the watch: no errors, and every picture it names is there.
//   node tools/check_faces.mjs
import fs from 'node:fs'
import vm from 'node:vm'

const names = p => new Proxy({}, { get: (_, k) => `${p}.${String(k)}` })
let bad = 0
for (const face of fs.readdirSync('faces').filter(f => f !== '5-akash')) {   // Akash has its own check: tools/akash/show.py
  for (const newer of [true, false]) {        // a watch with, and one without, altitude
    const made = [], pics = new Set(), said = []
    const missing = ['ALTITUDE']
    const hmUI = {
      widget: names('widget'), align: names('align'), show_level: names('show'), prop: names('prop'),
      data_type: new Proxy({}, { get: (_, k) => (!newer && missing.includes(k) ? undefined : `type.${String(k)}`) }),
      createWidget: (type, o) => {
        made.push([type, o])
        if ('type' in o && o.type === undefined) throw new Error('a data type this watch does not have')
        JSON.stringify(o, (k, v) => (typeof v === 'string' && v.endsWith('.png') && pics.add(v), v))
        return { setProperty() {} }
      }
    }
    const day = { sunrise: { hour: 6, minute: 12 }, sunset: { hour: 18, minute: 55 } }
    const hmSensor = { id: names('id'), createSensor: id => id === 'id.TIME'
      ? { hour: 8, minute: 36, event: names('event'), addEventListener() {} }
      : { getForecastWeather: () => ({ tideData: { data: [day] } }) } }
    const code = fs.readFileSync(`faces/${face}/watchface/index.js`, 'utf8')
    vm.runInNewContext(code, { hmUI, hmSensor, console: { log: m => said.push(m) }, WatchFace: f => { f.onInit(); f.build(); f.onDestroy() } })
    const gone = [...pics].filter(p => !fs.existsSync(`faces/${face}/assets/trex3pro44/${p}`))
    const dim = made.filter(([, o]) => o.show_level === 'show.ONAL_AOD').length
    const ok = !gone.length && !said.length && dim > 5
    if (!ok) bad++
    console.log(ok ? 'ok ' : 'BAD', face, `${made.length} items, ${dim} on the dim screen, ${pics.size} pictures`, ...gone, ...said)
  }
}
process.exit(bad ? 1 : 0)
