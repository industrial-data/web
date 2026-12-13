// Durations in 24 fps frames, indexed by the incoming shot. Keep dialogue
// reverses compact, with more room for bright inserts and changes of location.
const wide = {
  length: 18,
  lengths: {4:24, 5:22, 9:24, 10:22, 18:12, 27:12, 31:14, 35:22, 36:14,
    45:12, 48:28, 52:24, 53:22, 54:24, 55:14, 56:22, 57:20, 58:28},
  result: 50,
  focus: [9,10,18,27,50,52,53],
  charts: [[6,6], [13,13], [15,16], [20,22], [24,25], [28,33], [37,43]],
  panels: [22,25,39,41,43]
}
const short = {
  length: 14,
  lengths: {1:12, 3:18, 4:18, 9:12, 13:12, 25:12, 26:18, 28:16,
    29:18, 30:22, 32:20, 33:18, 34:24},
  result: 27,
  focus: [9,13,27,28,29],
  charts: [[6,7], [10,11], [14,15], [17,18], [21,23]],
  panels: [7,11,15,22]
}

function windowAt(plan, shot) {
  // Keep the result off the monitor until the original lab cue. At the ends
  // of chart sequences, reveal the backplate only while the chart is up.
  if (shot === plan.result) return [0,12]
  if (plan.panels.includes(shot)) return [12,12]
  if (plan.charts.some(([first]) => first === shot)) return [0,16]
  if (plan.charts.some(([,last]) => last + 1 === shot)) return [16,0]
  const half = (plan.lengths[shot] ?? plan.length) / 2
  return [half,half]
}

function smooth(x) {
  const u = Math.max(0, Math.min(1, x))
  return u*u*(3-2*u)
}

// Work at delivery resolution. Only the less visible side of a centred
// dissolve needs an edge exposure. The live take always runs at native speed.
module.exports = function transitions(createCanvas, portrait, shot, first, last) {
  const plan = portrait ? short : wide
  const [w,h] = portrait ? [1080,1920] : [1920,810]
  const plate = createCanvas(w,h)
  const c = plate.getContext('2d')
  const focus = plan.focus.includes(shot) || plan.focus.includes(shot+1)
    ? createCanvas(w,h) : null
  c.imageSmoothingQuality = 'low'
  const [lead,head] = windowAt(plan,shot)
  const [tail,lag] = windowAt(plan,shot+1)
  if (head + tail > last-first) throw Error('Overlapping transitions at shot '+shot)
  return (frame, current, previous, next) => {
    const start = frame-first+.5, end = last-frame-.5
    const incoming = previous && start < head
    const outgoing = next && end < tail
    if (!incoming && !outgoing) return current
    const boundary = incoming ? shot : shot+1
    const alpha = incoming ? smooth((head-start)/(lead+head)) : smooth((tail-end)/(tail+lag))
    c.drawImage(current,0,0,w,h)
    c.globalAlpha = alpha
    c.drawImage(incoming ? previous : next,0,0,w,h)
    // Keep the dark field behind changing graphics. Without it the camera
    // flashes through for a few frames between two nearly opaque charts.
    if (plan.panels.includes(boundary)) {
      // Compensate for the chart's own fading background. Leave enough
      // camera detail to carry the eye across the gap between labels.
      const gain = smooth((incoming ? start : end) / 12)
      c.globalAlpha = .74 * (1-gain) / (1-.74*gain)
      c.fillStyle = '#010c16'
      c.fillRect(0,0,w,h)
    }
    c.globalAlpha = 1
    // Let faces and printed words fall out of focus as the two angles cross.
    // Captions are drawn afterwards and stay sharp throughout.
    if (plan.focus.includes(boundary)) {
      const radius = 22 * (4*alpha*(1-alpha))**2
      if (radius > .5) {
        const lens = focus.getContext('2d')
        lens.clearRect(0,0,w,h)
        lens.filter = 'blur('+radius+'px)'
        lens.drawImage(plate,0,0)
        return focus
      }
    }
    return plate
  }
}
