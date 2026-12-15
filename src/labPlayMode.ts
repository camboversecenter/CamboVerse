/** Pixels from the window edge, and mouse pixels per tick (about 45° a second). */
const EDGE=24,EDGE_SPEED=6;

/**
 * Mouse and keyboard play for the local VR simulator. The emulator expects real
 * pointer lock, which embedded browser panes refuse, so this reports its canvas
 * as the locked element and covers the page instead. Esc ends it.
 */
export function startPlay(canvas:Element,onEnd?:()=>void):()=>void {
  const shield=document.createElement('div');
  shield.className='lab-vr-play';
  shield.addEventListener('contextmenu',e=>e.preventDefault());
  // The cursor is still free, so it can run out of window: keep turning at an edge.
  let push=[0,0];
  const side=(at:number,size:number)=>at<EDGE?-EDGE_SPEED:at>size-EDGE?EDGE_SPEED:0;
  shield.addEventListener('mousemove',e=>{push=[side(e.clientX,window.innerWidth),side(e.clientY,window.innerHeight)];});
  shield.addEventListener('mouseleave',()=>{push=[0,0];});
  const edge=window.setInterval(()=>{
    if(!push[0]&&!push[1])return;
    document.dispatchEvent(Object.defineProperties(new MouseEvent('mousemove'),{movementX:{value:push[0]},movementY:{value:push[1]}}));
  },16);
  let playing=true;
  const changed=()=>document.dispatchEvent(new Event('pointerlockchange'));
  const stop=()=>{
    if(!playing)return;
    playing=false;
    window.removeEventListener('keydown',onKey);
    window.clearInterval(edge);
    shield.remove();
    Reflect.deleteProperty(document,'pointerLockElement');
    changed();
    onEnd?.();
  };
  const onKey=(e:KeyboardEvent)=>{if(e.code==='Escape')stop();};
  window.addEventListener('keydown',onKey);
  // A focused button would also react to Enter and Space.
  (document.activeElement as HTMLElement|null)?.blur?.();
  document.body.append(shield);
  Object.defineProperty(document,'pointerLockElement',{configurable:true,get:()=>canvas});
  changed();
  return stop;
}
