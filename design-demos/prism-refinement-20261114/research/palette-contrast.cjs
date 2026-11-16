const fs = require('node:fs');
const path = require('node:path');
const root = 'E:/Codex存储/KEICurator/.tmp';
const css = fs.readFileSync(path.join(root, 'prism-v2-palettes.css'), 'utf8');
const rgb = hex => [1,3,5].map(index => parseInt(hex.slice(index, index + 2), 16));
const lum = color => color.map(value => value / 255).map(value => value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4).reduce((sum, value, index) => sum + value * [.2126,.7152,.0722][index], 0);
const ratio = (a,b) => (Math.max(lum(a),lum(b)) + .05) / (Math.min(lum(a),lum(b)) + .05);
const checks = [];
for (const match of css.matchAll(/\[data-palette="(blue|jade|graphite)"\]\s*\{([^}]+)\}/g)) {
  const palette = match[1];
  const tokens = Object.fromEntries([...match[2].matchAll(/--([\w-]+):\s*([^;]+);/g)].map(m => [m[1],m[2].trim()]));
  const add = (foreground, background, minimum = 4.5, actualBackground = null) => {
    const contrast = ratio(rgb(foreground === 'white' ? '#ffffff' : tokens[foreground]), actualBackground || rgb(tokens[background]));
    checks.push({palette,foreground,background,ratio:+contrast.toFixed(2),minimum,passed:contrast >= minimum});
  };
  add('white','accent'); add('white','accent-strong'); add('accent','accent-soft');
  for (const background of ['surface','bg','glow']) {
    add('ink',background); add('muted',background);
    const glassValues = tokens.glass.match(/[\d.]+/g).map(Number);
    const blended = rgb(tokens[background]).map((value,index) => glassValues[index]*glassValues[3] + value*(1-glassValues[3]));
    add('ink',`glass over ${background}`,4.5,blended);
    add('muted',`glass over ${background}`,4.5,blended);
  }
  for (const foreground of ['success','warning','danger']) add(foreground,'surface');
  add('chart-secondary','surface',3);
  add('accent','surface');
}
const result = {
  method:'WCAG sRGB relative luminance; RGBA glass composited over declared solid palette endpoints. Not a rendered-page or arbitrary-image compliance claim.',
  checks,
  passed:checks.filter(item => item.passed).length,
  failed:checks.filter(item => !item.passed).length,
};
fs.writeFileSync(path.join(root, 'prism-v2-palette-contrast.json'), JSON.stringify(result,null,2)+'\n', 'utf8');
for(const palette of ['blue','jade','graphite']) console.log(JSON.stringify({palette,checks:checks.filter(c=>c.palette===palette)}));
if(result.failed)process.exitCode=1;
