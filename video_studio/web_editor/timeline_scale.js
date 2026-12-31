/* Escala de vista y separación de marcas de la regla. */
(function(root) {
  const MIN=1, MAX=160;
  function scale(value) {
    const n=Number(value);
    return Number.isFinite(n)?Math.max(MIN,Math.min(MAX,Math.round(n))):MIN;
  }
  function position(value) {
    return Math.round(100*Math.log(scale(value)/MIN)/Math.log(MAX/MIN));
  }
  function fromPosition(value) {
    const n=Math.max(0,Math.min(100,Number(value)||0));
    return scale(MIN*Math.pow(MAX/MIN,n/100));
  }
  function tickSeconds(pixelsPerSecond) {
    const needed=64/scale(pixelsPerSecond);
    const power=Math.pow(10,Math.floor(Math.log10(Math.max(1,needed))));
    return [1,2,5,10].map(n=>n*power).find(n=>n>=needed)||power*10;
  }
  const api={MIN,MAX,scale,position,fromPosition,tickSeconds};
  if(typeof module!=='undefined'&&module.exports) module.exports=api;
  else root.TimelineScale=api;
})(globalThis);
