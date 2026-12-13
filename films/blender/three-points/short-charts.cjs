// The portrait edit has its own performances. Keep all labels above the speaker bar at y=1280.
module.exports = function shortCharts(editor, models) {
  const {data, fade, space, display, mono, cap, rect, dot, line, glow, mix, e,
    white, gray, ice, gold, edl} = editor
  const {tree, pair, misses, leaves, pct, plot, partition, neurons, dependence,
    yieldMap, net2, net3, trial, predict} = models
  const coral = '#ff918b', mid = 508
  function heading(label, detail = '', color = ice) {
    rect(88,234,50,6,color)
    cap(label,157,236,30,color,'left',3)
    if (detail) mono(detail,933,236,29,gray,'right',0)
  }

  function branches(t, {heat,first,second,win}) {
    const cool = 331, hot = 774
    function fork(x,y,ends,u) {
      const col = '#96cadc'
      line(x,y,x,y+18,col,3)
      for (const end of ends) {
        line(x,y+18,mix(x,end,u),y+18,col,3)
        dot(end,y+18+20*u,6,col)
        line(end,y+18,end,y+18+20*u,col,3)
      }
    }
    heading('ONE DECISION TREE')
    fade(1-e((t-49.04)/.16), () => mono(data.t.length+' samples',933,236,30,gray,'right'))
    fade(win, () => cap('SWEET SPOT',933,236,31,leaves[2],'right',3))
    display('Temperature',mid,314,53,white,'center')
    fade(heat, () => {
      fork(mid,354,[cool,hot],heat)
      display('Below 66.5 °C',cool,433,42,ice,'center')
      display('66.5 °C and up',hot,433,40,leaves[0],'center')
      display(pct(tree.means[0]),hot,490,49,leaves[0],'center')
    })
    const xs = [208, mid, 810]
    fade(first, () => {
      display('Flow  (std m³/h)',cool,490,39,white,'center')
      fork(cool,523,xs,first)
    })
    xs.forEach((x,j) => fade(j===0 ? first : second, () => {
      const col = leaves[j+1]
      mono(['< 372','372 – 507','≥ 507'][j],x,594,33,white,'center',0)
      if (j === 1) glow(x,652,174,col,.27*win,.44)
      display(pct(tree.means[j+1]),x,652,j===1?64:49,col,'center')
    }))
    fade(win, () => line(397,699,619,699,leaves[2],5))
  }

  function twoSamples(t) {
    heading('SAME LOW-FLOW BRANCH')
    const cols = [500,803], colors = [ice,coral]
    for (const [j,x] of cols.entries()) {
      mono(j?'09 DEC 2016':'12 MAR 2017',x,320,31,colors[j],'center',0)
    }
    const rows = [
      ['Temperature',s=>s.temp.toFixed(2)+' °C',52.03],
      ['Flow',s=>s.flow.toFixed(1),52.29],
      ['Yield',s=>pct(s.yieldPct),53.09],
    ]
    rows.forEach(([label,format,start],i) => fade(e((t-start)/.25), () => {
      const y = 402+97*i
      display(label,88,y,39,gray)
      if (i===1) mono('std m³/h',190,y,26,gray,'left',0)
      pair.forEach((s,j) => display(format(s),cols[j],y,i===2?58:45,
        i===2?colors[j]:white,'center'))
      if (i<2) line(89,y+48,933,y+48,'#a1c9da52',2)
    }))
    fade(e((t-53.47)/.32), () => {
      const gap = pair[0].yieldPct-pair[1].yieldPct
      display(gap.toFixed(2)+' yield points apart',mid,674,49,gold,'center')
    })
  }

  function treeStory(t) {
    space(.949)
    const scene = {
      enter:u => e((t-46.32-.46*u)/.31),
      heat:e((t-47.4)/.53), first:e((t-48.06)/.53), second:e((t-48.52)/.51),
      win:e((t-49.2)/.32), wait:e((t-50.81)/.16), hit:e((t-51.2)/.29),
      focus:e((t-51.79)/.34), zoom:e((t-51.95)/.83)
    }
    fade(1-e((t-50.65)/.16), () => branches(t,scene))
    fade(scene.wait*(1-e((t-51.7)/.2)), () => {
      heading('DECISION TREE',data.t.length+' samples',coral)
      display(misses.length+' large errors',85,409,87,white)
      display('Off by '+tree.cutoff+' yield points or more',87,542,50,coral)
    })
    fade(e((t-51.9)/.22), () => twoSamples(t))
    partition(plot(211,744,704,374,scene.zoom),scene)
  }

  // Use the original held-out predictions before rounding either displayed RMSE.
  const [base,withPressure] = data.pred.slice(2).map(predictions =>
    Math.sqrt(predictions.reduce((sum,v,i) => sum+(v-data.test[i])**2, 0)/data.test.length))
  const gain = 100*(1-withPressure/base)

  function test(t) {
    heading(data.test.length+' HELD-OUT SAMPLES','RMSE / YIELD POINTS')
    for (const [i,v] of [base,withPressure].entries()) {
      const y = 318+115*i, color = i ? ice : gold
      const amount = e((t-63.98-i*.32)/.44)
      cap(i?'WITH PRESSURE CHANGE':'TEMPERATURE + FLOW',88,y,28,color)
      rect(89,y+34,603*amount*v/base,27,color)
      fade(amount, () => display(v.toFixed(3),926,y+37,55,color,'right'))
    }
    fade(e((t-64.87)/.38), () => display(gain.toFixed(1)+'% lower error',85,572,65,white))
  }

  function forecast() {
    heading('MODEL FORECAST','STABLE PRESSURE')
    const value = predict(net3,...trial)
    display(value.toFixed(1)+'%',84,405,155,gold)
    display(trial[0]+' °C    /    '+trial[1]+' std m³/h',88,558,52,white)
  }

  return (t,fx) => {
    if (fx==='tree' || fx==='pair') {
      fade(e((t-edl[17][0])/.42)*e((edl[19][0]-t)/.42), () => treeStory(t))
    } else if (fx==='nn') {
      const s = t-edl[21][0]
      fade(e(s/.42)*e((edl[22][0]-t)/.42), () => {
        space(.94)
        heading('NEURAL NETWORK','3 INPUTS')
        neurons(s)
        dependence(s)
      })
    } else if (fx==='test' || fx==='predict') {
      const stable = fx==='predict'
      fade(e((t-edl[22][0])/.42)*e((edl[24][0]-t)/.42), () => {
        const change = t-edl[23][0]
        space(.94-.11*e(change/.42))
        // Keep the axes and samples in place while the fitted surface changes.
        const opacity = e(Math.abs(change)/.34)
        fade(opacity, () => {
          if (stable) forecast()
          else test(t)
        })
        yieldMap(stable?net3:net2,opacity*e((t-64.08)/.59),e((t-66.99)/.48),opacity)
      })
    } else {
      return false
    }
    return true
  }
}
