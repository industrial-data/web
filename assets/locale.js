// Presentation only. Never translate raw sensor names, measurement keys or control values.
window.SiteLanguage = (() => {
  const terms = window.SiteLabels;
  function label(value) {
    if (typeof value !== 'string') return value;
    const key = value.trim().replace(/\s+/g,' ');
    if (Object.hasOwn(terms,key)) return terms[key];
    if (key.includes(' · ')) return key.split(' · ').map(label).join(' · ');
    const instruction = 'Select a plotted value, or use the left and right arrow keys.';
    if (key.endsWith(instruction)) {
      const axes = key.slice(0,-instruction.length-2).split(' by ').map(label);
      return axes.join(' / ') + '. ' + label(instruction);
    }
    const range = key.match(/^(-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?)$/);
    if (range) return range[1]+' – '+range[2];
    const wins = key.match(/^X2 beats noise in (.+%) of refits$/);
    if (wins) return label('X2 beats noise in')+' '+wins[1];
    const solvent = key.match(/^([0-9.,]+%) residual solvent$/);
    if (solvent) return solvent[1]+' '+label('residual solvent');
    const tagged = key.match(/^(Batch|Trial|Tree|Run|Row|Sample|Bootstrap sample) (\d+)(.*)$/);
    if (tagged) return label(tagged[1])+' '+tagged[2]+(tagged[3]?' '+label(tagged[3]):'');
    const numbered = key.match(/^(\d+) (samples|trials|records|refits|splits|retained splits|terminal groups)$/);
    if (numbered) return numbered[1]+' '+label(numbered[2]);
    for (const prefix of ['Ring marks its first use at split','X3 stays at the upper bound from trial',
                          'response','Noise span','First noise split at','Pressure change','Flow','Yield','Temperature']) {
      if (key.startsWith(prefix+' ')) return label(prefix)+key.slice(prefix.length);
    }
    return key;
  }
  function design(name,above) {
    const result = above.length===3 ? label('exceeds the random reference in all three designs.')
      : !above.length ? label('falls at or below the random reference in every design.')
      : label('exceeds the random reference in')+' '+above.map(label).join(', ')+'.';
    return name+' '+result+' '+label(name==='X3'
      ? 'X3 is absent from the benchmark equation. Any importance it receives illustrates the credit a fitted model can assign to an inert factor.'
      : 'The importance of an active factor depends on where the design samples the response.');
  }
  return {label,design};
})();
