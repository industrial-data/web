// The two English edits share the fits, samples and chart geometry, with separate clocks.
const {tree, net2, net3, trial, profiles, hull} = require('./assets/yield-models.json')
const [warm, low, high] = tree.splits
const paper = '#061a25', rule = '#a1c9da42', red = '#ff414d'
const leaves = ['#b19af9', '#47cdef', '#f4e565', '#64e79b']

function predict(net, temp, flow, pressure) {
  const [a, b, d] = net.weights
  let value = net.offset
  for (let j = 0; j < net.bias.length; j++) {
    const z = net.bias[j] + a[j]*temp + b[j]*flow + (d ? d[j]*pressure : 0)
    value += net.output[j]*Math.tanh(z)
  }
  return value
}

module.exports = function makeCharts(editor) {
  const {c, data, createCanvas, fade, space, header, display, mono, cap, rect, dot, line, path,
    glow, zone, ramp, mix, e, out, white, gray, ice, gold, edl, portrait} = editor
  const samples = data.t.map((temp, i) => {
    const flow = data.f[i], yieldPct = data.y[i]
    const leaf = temp >= warm ? 0 : flow < low ? 1 : flow < high ? 2 : 3
    return {temp, flow, yieldPct, leaf, error: yieldPct - tree.means[leaf]}
  })
  const misses = samples.filter(p => Math.abs(p.error) >= tree.cutoff)
  const pair = tree.pair.map(i => samples[i])
  const counts = leaves.map((_, i) => samples.filter(p => p.leaf === i).length)
  const pct = v => v.toFixed(2) + '%'
  const inset = (x, y, w, h, color, width) => {
    c.strokeStyle = color
    c.lineWidth = width
    c.strokeRect(x, y, w, h)
  }

  function plot(x, y, w, h, zoom = 0) {
    // Zoom about the pair without breaking the correspondence between points and axes.
    const left = mix(190, 347, zoom), right = mix(610, 368, zoom)
    const bottom = mix(42, 47.5, zoom), top = mix(77, 51.5, zoom)
    return {
      x, y, w, h, right: x+w, bottom: y+h,
      X: v => x + w*(v-left)/(right-left),
      Y: v => y + h*(top-v)/(top-bottom),
    }
  }

  function axes(p, compact = 0, treeTicks = false, zoom = 0) {
    const {x, y, w, h, X, Y} = p
    const size = portrait ? 30 : 25 - 3*compact
    const labelSize = portrait ? 37 : 31-3*compact
    const flowTicks = treeTicks ? [200, low, high, 600] : [200, 300, 400, 500, 600]
    const tempTicks = treeTicks ? [45, 55, warm, 75] : [45, 55, 65, 75]
    function scale(ft, tt, split) {
      for (const v of ft) {
        const co = split && (v === low || v === high) ? white : gray
        line(X(v), y, X(v), y+h, rule, 1)
        mono(String(Math.round(v)), X(v), y+h+32, size, co, 'center', 0)
      }
      for (const v of tt) {
        line(x, Y(v), x+w, Y(v), rule, 1)
        mono(v === warm ? v.toFixed(1) : String(v), x-16, Y(v), size,
          v === warm ? white : gray, 'right', 0)
      }
    }
    fade(1-e(zoom*5), () => scale(flowTicks, tempTicks, treeTicks))
    fade(e((zoom-.96)*25), () => scale([350, 355, 360, 365], [48, 49, 50, 51], false))
    line(x,y,x,y+h,'#8fb1be',1.8)
    line(x,y+h,x+w,y+h,'#8fb1be',1.8)
    display('FlowC1  (std m³/h)', x+w/2, y+h+83, labelSize, gray, 'center')
    c.save()
    c.translate(x-(portrait ? 125 : 112-16*compact), y+h/2)
    c.rotate(-Math.PI/2)
    display('Temp1  (°C)', 0, 0, labelSize, gray, 'center')
    c.restore()
  }

  // The actual tree and the corresponding lines on the scatter share one clock.
  function diagram(t, heat, first, second, win) {
    const root = 1450, cool = 1295, hot = 1674, y = 332
    function fork(x, y, ends, amount) {
      const col = '#96cadc'
      fade(amount, () => {
        line(x,y,x,y+22,col,2.7)
        for (const end of ends) {
          line(x,y+22,mix(x,end,amount),y+22,col,2.7)
          line(end,y+22,end,y+22+22*amount,col,2.7)
          dot(end,y+22+22*amount,5.5,col)
        }
      })
    }
    function result(i, x, y) {
      const best = i === 2, col = leaves[i]
      if (best) glow(x,y,152,col,.2*win,.52)
      display(pct(tree.means[i]),x,y,best?53:43,col,'center')
      mono(counts[i]+' samples',x,y+(i === 0 ? 41 : 51),22,gray,'center',0)
    }
    fade(e((t-135.05)/.7), () => {
      display('Temperature',root,297,43,white,'center')
      fork(root,y,[cool,hot],heat)
    })
    fade(heat, () => {
      display('Below 66.5 °C',cool,411,32,ice,'center')
      display('66.5 °C and up',hot,411,32,leaves[0],'center')
      result(0, hot, 465)
    })
    fade(first, () => {
      display('Flow  (std m³/h)',cool,470,32,white,'center')
      fork(cool,516,[1190,1425,1660],first)
    })
    for (const [j,x] of [1190,1425,1660].entries()) {
      fade(j === 0 ? first : second, () => {
        mono(['< 372','372 – 507','≥ 507'][j],x,596,26,white,'center',0)
        result(j+1,x,647)
      })
    }
    fade(win, () => {
      line(1332,731,1518,731,leaves[2],4)
      cap('SWEET SPOT',1425,762,22,leaves[2],'center',3)
    })
  }

  function partition(p, {compact = 0, zoom, focus, heat, first, second, win, wait, hit, enter}) {
    const {x,y,w,h,X,Y,right,bottom} = p
    const a = Y(warm), b = X(low), d = X(high)
    const alpha = [heat, first, second, second]
    const r = 7.5-2*compact + zoom*2
    rect(x,y,w,h,'#03152180')
    zone(x,y,w,h,() => {
      fade(1-focus, () => {
        fade(heat, () => rect(x,y,w,a-y,leaves[0]+'20'))
        fade(first, () => rect(x,a,b-x,bottom-a,leaves[1]+'15'))
        fade(second, () => {
          rect(b,a,d-b,bottom-a,leaves[2]+'1b')
          rect(d,a,right-d,bottom-a,leaves[3]+'19')
        })
        fade(win*(1-wait), () => {
          rect(b,a,d-b,bottom-a,leaves[2]+'20')
          inset(b+2,a+2,d-b-4,bottom-a-4,leaves[2],4)
        })
        const stroke = wait ? '#bbd7df95' : '#f8f6df'
        fade(heat, () => line(x,a,x+w*heat,a,stroke,3.8))
        for (const [u,split] of [[b,first],[d,second]]) {
          fade(split, () => line(u,a,u,a+split*(bottom-a),stroke,3.8))
        }
      })
    })
    axes(p, compact, true, zoom)
    zone(x,y,w,h,() => {
      for (const [i,s] of samples.entries()) {
        const px = X(s.flow), py = Y(s.temp)
        if (px < x-r || px > right+r || py < y-r || py > bottom+r) continue
        const emphasis = (s.leaf === 2 ? 1 : 1-.34*win) * (1-.52*wait)
        fade(enter(i/samples.length)*mix(emphasis,.52,focus), () => {
          dot(px,py,r+1.5,paper)
          dot(px,py,r,focus > .5 ? ice : '#9dd4e5')
          fade(alpha[s.leaf]*(1-focus), () => dot(px,py,r,leaves[s.leaf]))
        })
      }
      fade(wait*(1-focus), () => {
        for (const s of misses) {
          const px = X(s.flow), py = Y(s.temp), radius = r+3.3
          glow(px,py,35,red,.46)
          dot(px,py,radius+2,paper)
          dot(px,py,radius,red)
          dot(px,py,radius+1,'#ffb8ad',1.8)
          fade(1-hit, () => dot(px,py,radius+3+hit*21,red,2.5))
        }
      })
      // March is above the leaf mean. Only December meets the large-error cutoff.
      fade(focus, () => {
        for (const [j,s] of pair.entries()) {
          const px = X(s.flow), py = Y(s.temp), col = j ? red : ice
          glow(px,py,54,col,.46)
          dot(px,py,14,paper)
          dot(px,py,10,col)
          dot(px,py,18,col,2.2)
          fade(e((zoom-.98)/.02), () => {
            const sign = j ? -1 : 1
            path([[px+sign*13,py+sign*13],[px+sign*82,py+sign*82],
              [px+sign*110,py+sign*82]],col,2.4)
            cap(j?'DEC':'MAR',px+sign*122,py+sign*82,portrait?32:25,j?'#ff8b89':ice,
              j?'right':'left',2)
          })
        }
      })
    })
  }

  function comparison(t) {
    header('THE EXCEPTION','Two samples in the same branch','LOW FLOW    /    MEAN  '+pct(tree.means[1]))
    const cols = [1372,1670], colors = [ice, '#ff918b']
    for (let j=0; j<2; j++) {
      mono(j?'09 DEC 2016':'12 MAR 2017',cols[j],298,27,colors[j],'center',0)
    }
    const rows = [
      ['Temperature',s => s.temp.toFixed(2)+' °C',154.38],
      ['Flow',s => s.flow.toFixed(1)+' std m³/h',156.23],
      ['Yield',s => pct(s.yieldPct),159.46],
    ]
    rows.forEach(([label,format,start],i) => fade(e((t-start)/.65), () => {
      const y = 391+i*101
      display(label,990,y,33,gray)
      pair.forEach((s,j) => display(format(s),cols[j],y,[43,36,55][i],
        i === 2 ? colors[j] : white,'center',278))
      if (i !== 2) line(990,y+52,1800,y+52,rule,2)
    }))
    fade(e((t-160.46)/.51), () => {
      path([[1372,648],[1372,668],[1670,668],[1670,648]],gold,2.4)
      display((pair[0].yieldPct-pair[1].yieldPct).toFixed(2)+' yield points',
        1521,722,42,gold,'center')
    })
  }

  function treeStory(t) {
    const shrink = e((t-147.34)/1.04)
    const expand = e((t-154.2)/.71)
    const compact = shrink-expand
    const focus = e((t-154.86)/.54)
    const zoom = e((t-155.22)/1.48)
    fade(1-shrink+e((t-154.2)/.24), () => space(.935))
    fade(compact, () => {
      const shade = c.createLinearGradient(0,0,894,0)
      for (const [at,col] of [[0,'#020f19fa'],[.56,'#03131ef5'],[.7,'#03131ee0'],[1,'#03131e00']])
        shade.addColorStop(at,col)
      rect(0,0,900,810,shade)
      fade(e((t-147.86)/.44)*(1-e((t-152.12)/.16)), () => {
        cap('THE SWEET SPOT',71,91,25,leaves[2],'left',4)
        display(pct(tree.means[2])+' mean yield',68,157,53,white)
      })
      fade(e((t-152.28)/.16)*(1-e((t-154.17)/.23)), () => {
        cap('TREE  /  '+misses.length+' LARGE ERRORS',71,91,24,'#ff918b','left',3)
        display('Off by '+tree.cutoff+' points or more',68,157,44,white)
      })
    })
    fade(1-e((t-147.34)/.5), () => header('ONE DECISION TREE','Where is average yield highest?',
      samples.length+' SAMPLES    /    MEAN YIELD'))
    fade(e((t-154.4)/.39), () => comparison(t))
    const p = plot(mix(211,144,compact),mix(263,235,compact),
      mix(811-138*expand,438,compact),mix(397,388,compact),zoom)
    const heat = e((t-137.48)/1.21), first = e((t-140.48)/1.0)
    const second = e((t-141.52)/.96), win = e((t-142.65)/1.12)
    fade(1-e((t-147.34)/.62), () => diagram(t,heat,first,second,win))
    partition(p, {compact, zoom, focus, heat, first, second, win,
      wait:e((t-152.25)/.2), hit:e((t-152.69)/.36), enter:u=>out((t-135.08-.85*u)/.55)})
  }

  function neurons(s, compare = 0) {
    const input = portrait ? [[361,389],[361,504],[361,619]] : [[343,352],[343,497],[343,642]]
    const hidden = Array.from({length:5}, (_,j) => [
      (portrait?582:516)+12*Math.sin(s*.76+j*1.5),
      (portrait?504+(j-2)*79:492+(j-2)*101)+6*Math.cos(s*.82+j)])
    const output = portrait ? [817,504] : [694,493]
    const pressure = (portrait ? e((s-.08)/.54) : e((s-.42)/.92))*(1-compare)
    function signal([x,y],[u,v],col,phase) {
      line(x,y,u,v,col+'8a',2.2)
      const q = (s*.79+phase)%1
      glow(mix(x,u,q),mix(y,v,q),20,col,.5)
      dot(mix(x,u,q),mix(y,v,q),3.7,white)
    }
    function orb([x,y],r,col) {
      glow(x,y,68,col,.32)
      dot(x,y,r+2.6,col)
      dot(x,y,r,paper)
      dot(x,y,r*.45,col)
      dot(x-2,y-2,2,white)
    }
    for (const [j,h] of hidden.entries()) {
      input.forEach((v,i) => fade(i===2 ? pressure : 1, () =>
        signal(v,h,i===2?gold:ice,.2*j+.1*i)))
      signal(h,output,ice,.5+.18*j)
    }
    input.forEach((p,i) => fade(i===2 ? .18+.82*pressure : 1, () => {
      orb(p,17,i===2?gold:ice)
      display(['Temperature','Flow','|Δ pressure|'][i],p[0]-39,p[1],portrait?42:34,
        i===2?gold:white,'right')
    }))
    hidden.forEach((p,j) => orb(p,14+1.6*Math.sin(4*s+j),ice))
    orb(output,22,gold)
    display('Yield',output[0]+12,output[1]+60,portrait?46:36,white,'center')
  }

  function dependence(s) {
    const y = v => 607-(v-66)*57
    const start = portrait ? 167 : 897, w = portrait ? 208 : 254
    if (portrait) {
      c.save()
      c.translate(0,491)
      cap('PARTIAL DEPENDENCE',88,252,30,ice,'left',3)
      mono('MEAN YIELD',934,252,29,gray,'right',1)
    } else {
      cap('PARTIAL DEPENDENCE',start,281,24,ice,'left',3)
      mono('MEAN PREDICTED YIELD',1797,281,24,gray,'right',1)
    }
    for (const v of (portrait ? [66,68,70] : [66,67,68,69,70])) {
      mono(v+'%',start-21,y(v),portrait?29:24,gray,'right',0)
    }
    // Same vertical scale throughout. Signed pressure changes of either sign have
    // identical predictions because the third input is their absolute value.
    for (const [j,i] of [2,1,0].entries()) {
      const {range:[lo,hi],values} = profiles[i]
      const x = start+(portrait?270:320)*j, col = j===0 ? gold : ice
      const X = f => x+w*f
      rect(x,326,w,281,'#08243186')
      for (let v=66;v<=70;v++) line(x,y(v),x+w,y(v),rule,1.4)
      line(x,326,x,607,'#95c3ce85',1.5)
      const reference = i === 2 ? 0 : trial[i]
      const ticks = [lo,reference,hi]
      for (const v of ticks) {
        const a = X((v-lo)/(hi-lo))
        line(a,607,a,614,gray,1.4)
        const labelX = portrait ? a+(v===lo?7:v===hi?-7:0) : a
        mono((i===2 && v>0?'+':'')+v,labelX,641,portrait?27:23,v===reference?col:gray,'center',0)
      }
      display(['Temp1  (°C)','FlowC1  (std m³/h)','Δ PressureC1'][i],x+w/2,710,
        portrait?34:31,col,'center',portrait?249:282)
      const reveal = out(portrait ? (s-.12-j*.11)/1.14 : (s-.47-j*.39)/2.21)
      const curve = values.map((v,k) => [X(k/(values.length-1)),y(v)])
      const u = (reference-lo)/(hi-lo), k = u*(values.length-1)
      const guide = [X(u),y(mix(values[Math.floor(k)],values[Math.ceil(k)],k%1))]
      zone(x-4,318,(w+8)*reveal,293,() => {
        const fill = c.createLinearGradient(0,346,0,607)
        fill.addColorStop(0,col+'55')
        fill.addColorStop(1,col+'03')
        c.beginPath()
        c.moveTo(x,607)
        for (const p of curve) c.lineTo(...p)
        c.lineTo(x+w,607)
        c.closePath()
        c.fillStyle = fill
        c.fill()
        path(curve,col,5)
      })
      fade(e(portrait ? (s-.92-j*.11)/.34 : (s-1.98-j*.39)/.56), () => {
        c.setLineDash([6,7])
        line(guide[0],guide[1],guide[0],607,col,2)
        c.setLineDash([])
        glow(...guide,33,col,.52)
        dot(...guide,10,paper)
        dot(...guide,7,white)
      })
    }
    if (portrait) c.restore()
  }

  // Iso-yield contours evaluated at pixel centres. Cache one field per cut.
  // Both the key and the map use the same ramp, in percentage points of yield.
  const scale = [[52,39,103],[65,67,142],[39,105,154],[23,143,144],
    [64,185,135],[176,211,85],[255,227,89]]
  function colorAt(v) {
    const u = Math.max(0,Math.min(6,v-66)), i = Math.min(5,Math.floor(u))
    return scale[i].map((a,j) => mix(a,scale[i+1][j],u-i))
  }
  const fields = new Map()
  function surface(net,p) {
    if (fields.has(net)) return fields.get(net)
    const {w,h} = p
    const canvas = createCanvas(w,h), ctx = canvas.getContext('2d')
    const pixels = ctx.createImageData(w,h)
    const grid = new Float64Array((w+1)*(h+1))
    for (let y=0;y<=h;y++) {
      for (let x=0;x<=w;x++) {
        const flow = 190+420*(x+.5)/w, temp = 77-35*(y+.5)/h
        grid[y*(w+1)+x] = predict(net,temp,flow,trial[2])
      }
    }
    for (let y=0;y<h;y++) {
      for (let x=0;x<w;x++) {
        const k = y*(w+1)+x, v = grid[k], level = Math.round(v*2)/2
        // Convert a difference in yield to the local distance in screen pixels.
        const slope = Math.hypot(grid[k+1]-v,grid[k+w+1]-v)
        const dist = Math.abs(v-level)/Math.max(1e-8,slope)
        const important = level === 70
        const opacity = important ? .95*e(2.4-dist) : .35*e(1.25-dist)
        const rgb = colorAt(v)
        const offset = 4*(y*w+x)
        for (let j=0;j<3;j++) {
          pixels.data[offset+j] = mix(rgb[j], important ? 255 : 12, opacity)
        }
        pixels.data[offset+3] = 255
      }
    }
    ctx.putImageData(pixels,0,0)
    fields.set(net,canvas)
    return canvas
  }

  function legend(x) {
    const key = c.createLinearGradient(1502,0,1718,0)
    scale.forEach((rgb,i) => key.addColorStop(i/6,'rgb('+rgb.join(',')+')'))
    dot(x+6,265,7,white)
    dot(x+6,265,4,paper)
    mono(samples.length+' samples',x+26,266,24,white,'left',0)
    line(1155,265,1193,265,white,3.8)
    mono('70% yield',1209,266,24,white,'left',0)
    mono('≤66%',1487,266,23,gray,'right',0)
    rect(1502,258,216,16,key)
    line(1646,255,1646,277,white,3)
    mono('≥72%',1733,266,23,gray,'left',0)
  }

  function yieldMap(net, reveal, pin = 0, label = 1) {
    const p = portrait ? plot(211,728,704,390) : plot(938,323,856,346)
    const {x,y,w,h,X,Y} = p
    if (portrait) {
      const key = c.createLinearGradient(689,0,847,0)
      scale.forEach((rgb,i) => key.addColorStop(i/6,'rgb('+rgb.join(',')+')'))
      fade(label, () => cap(net===net2?'2 INPUTS':'3 INPUTS',88,668,27,net===net2?gold:ice,'left',1))
      dot(258,668,8,white)
      dot(258,668,5,paper)
      mono(samples.length+' samples',280,668,26,white,'left',0)
      line(485,668,515,668,white,4)
      mono('70%',529,668,27,white,'left',0)
      mono('≤66%',677,668,27,gray,'right',0)
      rect(689,659,158,18,key)
      line(797,656,797,680,white,3)
      mono('≥72%',859,668,27,gray,'left',0)
    } else {
      legend(x)
    }
    rect(x,y,w,h,'#051a27ab')
    fade(reveal, () => {
      // Only shade flow/temperature combinations inside the training footprint.
      c.beginPath()
      hull.forEach(([temp,flow],i) =>
        i===0 ? c.moveTo(X(flow),Y(temp)) : c.lineTo(X(flow),Y(temp)))
      c.closePath()
      c.clip()
      c.drawImage(surface(net,p),x,y)
    })
    axes(p)
    for (const s of samples) {
      const a = X(s.flow), b = Y(s.temp)
      dot(a,b,5.6,'#efffffcd')
      dot(a,b,3.8,'#031826e6')
    }
    fade(pin, () => {
      const a = X(trial[1]), b = Y(trial[0])
      c.setLineDash([8,6])
      for (const [col,width] of [[paper,5],[white,2.4]]) {
        path([[x,b],[a,b],[a,p.bottom]],col,width)
      }
      c.setLineDash([])
      dot(a,b,21,paper,6)
      dot(a,b,21,white,3)
      dot(a,b,12,paper)
      dot(a,b,8,white)
    })
  }

  function networkStory(t) {
    const compare = e((t-190.3)/.78)
    space(.946)
    const heat = t>=190.3
    header('NEURAL NETWORK    /    YIELD MODEL',heat ?
      'Compare with temperature and flow alone' : 'How does each input change predicted yield?',
      '5 HIDDEN NEURONS')
    neurons(t-184.72,compare)
    fade(1-e((t-189.94)/.36), () => dependence(t-184.72))
    fade(e((t-190.3)/.49), () => yieldMap(net2,e((t-190.64)/.85)))
  }

  function forecast(t) {
    const s = t-203.41
    space(.74)
    ramp(0,0,1920,0,'#00091546','#001020b8')
    header('MODEL FORECAST    /    STABLE PRESSURE','Where does the model predict 70% or more?',
      '3 INPUTS')
    const pin = e((s-.77)/.72)
    yieldMap(net3,e(s/.7),pin)
    display(trial[0]+' °C',119,335,48,white)
    display(trial[1]+' std m³/h',119,406,48,white)
    fade(e((s-1.6)/.59), () => {
      display(predict(net3,...trial).toFixed(1)+'%',114,551,136,gold)
      mono('PREDICTED YIELD',122,660,28,white,'left',2)
      mono('BREAK-EVEN   70.0%',122,724,24,ice,'left',1)
    })
  }

  if (portrait) {
    return require('./short-charts.cjs')(editor, {
      tree, pair, misses, leaves, pct, plot, partition, neurons, dependence, yieldMap,
      net2, net3, trial, predict
    })
  }
  return (t,fx) => {
    if (t >= edl[28][0] && t < edl[34][0]) {
      fade(e((t-134.84)/.45)*e((163.08-t)/.44), () => treeStory(t))
    } else if (fx === 'network') {
      fade(e((t-184.72)/.41)*e((194.75-t)/.41), () => networkStory(t))
    } else if (fx === 'target') {
      fade(e((t-203.41)/.48)*e((208.56-t)/.48), () => forecast(t))
    } else {
      return false
    }
    return true
  }
}
