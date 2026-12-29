import {Easing, interpolate, spring} from 'remotion';

function fail(message) {
  console.error(message);
  process.exit(2);
}

let input = Buffer.alloc(0);
for await (const chunk of process.stdin) {
  if (input.length + chunk.length > 4096) fail('Limit the JSON request to 4096 bytes.');
  input = Buffer.concat([input, chunk]);
}
let request;
try {
  request = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(input));
} catch {
  fail('Provide a single UTF-8 JSON object on standard input.');
}
if (!request || typeof request !== 'object' || Array.isArray(request) ||
    Object.keys(request).some(k => !['title','frames','fps'].includes(k))) {
  fail('The only supported fields are title, fps and frames.');
}
const {title='LIGHT YEARS', fps=24, frames=96} = request;
if (typeof title !== 'string' || !title.trim() || [...title].length > 80 ||
    /[\p{Cc}\p{Cs}\p{Zl}\p{Zp}]/u.test(title)) fail('Use a one-line title of 1 to 80 characters.');
if (!Number.isInteger(fps) || fps < 12 || fps > 60) fail('fps must be an integer from 12 to 60.');
if (!Number.isInteger(frames) || frames < 12 || frames > 1800) fail('frames must be an integer from 12 to 1800.');

const end = frames - 1;
const enterFrames = Math.min(Math.round(1.2 * fps), Math.floor(end * .45));
const exitStart = Math.floor(frames * .75);
const bounds = {extrapolateLeft:'clamp', extrapolateRight:'clamp'};
const round = x => Number(x.toFixed(6));
const track = Array.from({length:frames}, (_,frame) => {
  const position = spring({fps, frame, durationInFrames:enterFrames,
    config:{mass:1, damping:13, stiffness:152}});
  const alpha = interpolate(frame,[0, Math.ceil(enterFrames*.37)],[0,1],
    {...bounds, easing:Easing.out(Easing.cubic)});
  const transition = interpolate(frame,[exitStart,end],[0,1],
    {...bounds, easing:Easing.inOut(Easing.cubic)});
  return {
    frame, opacity:round(alpha*(1-transition)),
    x:round(-160*(1-position) + 40*transition),
    y:round(185*(1-position) - 220*transition),
    scale:round(.78 + .22*position + .12*transition),
    rotation:round(-.115*(1-position) + .055*transition),
    transition:round(transition),
  };
});
process.stdout.write(JSON.stringify({title,fps,frames,track})+'\n');
